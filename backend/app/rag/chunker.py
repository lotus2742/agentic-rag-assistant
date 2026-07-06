from dataclasses import dataclass, field
import tiktoken
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.rag.parse import ParsedDocument

DEFAULT_CHUNK_SIZE = 512
DEFAULT_CHUNK_OVERLAP = 50
ENCODING_NAME = "cl100k_base"

@dataclass
class DocumentChunk:
    text: str
    chunk_index: int
    chunk_tokens: int
    metadata: dict = field(default_factory=dict)


"""
    计算文本经过指定编码后的 token 数量。

    Args:
        text (str): 要编码的文本。
        encoding_name (str): 编码器名称, 默认为 ENCODING_NAME。

    Returns:
        int: 编码后 token 的数量。
"""
def _content_tokens(text: str, encoding_name: str = ENCODING_NAME) -> int:
    enc = tiktoken.get_encoding(encoding_name)  # 获取指定名称的编码器
    return len(enc.encode(text))  # 返回编码后 token 的数量

def _build_splitter(chunk_size: int = DEFAULT_CHUNK_SIZE, chunk_overlap: int = DEFAULT_CHUNK_OVERLAP) -> RecursiveCharacterTextSplitter:
    """
    构建用于将文本分割成块的 RecursiveCharacterTextSplitter 实例。

    Args:
        chunk_size (int): 每个分块的最大 token 数量（通过 tiktoken 编码计算），默认为 DEFAULT_CHUNK_SIZE。
        chunk_overlap (int): 相邻分块之间的 token 重叠数量，默认为 DEFAULT_CHUNK_OVERLAP。

    Returns:
        RecursiveCharacterTextSplitter: 配置好的文本分块器。
    """
    return RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name=ENCODING_NAME,  # 使用 cl100k_base 编码器进行分词
        chunk_size=chunk_size,        # 设置每块的 token 数量上限
        chunk_overlap=chunk_overlap,  # 设置块之间的 token 重叠数
        separators=["\n\n", "\n", "。", "！", "？", ". ", "! ", "? ", " ", ""]  # 多种分割符，兼容中英文及常见标点
    )

def chunk_text(
    text: str, 
    *, 
    chunk_size: int = DEFAULT_CHUNK_SIZE, 
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP, 
    metadata_base: dict | None = None
) -> list[DocumentChunk]:
    if not text or not text.strip():
        return []
    
    splitter = _build_splitter(chunk_size, chunk_overlap)
    pieces = splitter.split_text(text)
    base = dict(metadata_base or {})
    chunks: list[DocumentChunk] = []

    for i, piece in enumerate(pieces):
        token_count = _content_tokens(piece)
        meta = {**base, "chunk_index": i, "chunk_tokens": token_count}
        chunks.append(
            DocumentChunk(
                text=piece, 
                metadata=meta, 
                chunk_tokens=token_count, 
                chunk_index=i
            )
        )
    
    return chunks

def chunk_document(
    # 将已解析的文档分块，生成带有元数据的文档分块列表
    parsed: ParsedDocument,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    doc_id: str | None = None,
    by_page: bool = False,
) -> list[DocumentChunk]:
    base_meta = {
        'source': parsed.filename,
        'file_type': parsed.file_type,
        **parsed.metadata,
    }
    if doc_id:
        base_meta['doc_id'] = doc_id
    
    if by_page and parsed.pages:
        all_chunks: list[DocumentChunk] = []
        idx = 0
        for page in parsed.pages:
            page_chunks = chunk_text(
                page.text,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                metadata_base={
                    **base_meta,
                    'page_num': page.page_num,
                },
            )
            for c in page_chunks:
                c.chunk_index = idx
                c.metadata["chunk_index"] = idx
                idx += 1
                all_chunks.append(c)
        return all_chunks

    return chunk_text(
        parsed.text,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        metadata_base=base_meta,
    )

