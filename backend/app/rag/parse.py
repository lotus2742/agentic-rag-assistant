
from dataclasses import dataclass, field
from pathlib import Path
import re

from pypdf import PdfReader

from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".md", ".txt"}

class UnsupportedFormatError(ValueError):
    pass

class EmptyDocumentError(ValueError):
    pass

@dataclass
class PageContent:
    page_num: int
    text: str

@dataclass
class ParsedDocument:
    text: str
    filename: str
    file_type: str
    page_count: int | None = None
    pages: list[PageContent] | None = None
    metadata: dict = field(default_factory=dict)

def _clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # 去除每行末尾多余的空格和制表符
    text = re.sub(r"[ \t]+\n", "\n", text)
    # 将连续三个及以上的换行缩减为两个，保留段落结构
    text = re.sub(r"\n{3,}", "\n\n", text)
    # 去除首尾多余空白字符
    return text.strip()

def _parse_pdf(path: Path) -> ParsedDocument:
    # 读取 PDF 文件
    reader = PdfReader(str(path))
    pages: list[PageContent] = []
    # 遍历每一页，提取和清洗文本
    for i, page in enumerate(reader.pages, start=1):
        raw = page.extract_text() or ""
        cleaned = _clean_text(raw)
        if cleaned:
            pages.append(PageContent(page_num=i, text=cleaned))
    
    # 拼接全部页面的文本
    full_text = "\n\n".join(page.text for page in pages)
    # 若整体无有效文本，则报错（如仅扫描图像的 PDF）
    if not full_text.strip():
        raise EmptyDocumentError(
            f"PDF '{path.name}' has no extractable text; "
            "it may be scanned/image-only (OCR not supported in MVP)."
        )
    # 返回解析后的文档对象
    return ParsedDocument(
        text=full_text,
        filename=path.name,
        file_type="pdf",
        page_count=len(pages),
        pages=pages,
        metadata={"source": path.name},
    )

def _parse_docx(path: Path) -> ParsedDocument:
    # 读取 DOCX 文件并解析为 ParsedDocument 对象
    doc = Document(str(path))  # 使用 python-docx 打开 DOCX 文件
    parts: list[str] = []      # 存放文档内容片段（段落和表格行）

    # 遍历文档中的段落，每个非空段落加入 parts
    for para in doc.paragraphs:
        t = para.text.strip()  # 去除段落首尾空白字符
        if t:
            parts.append(t)

    # 遍历所有表格，依次处理每个单元格
    for table in doc.tables:
        for row in table.rows:
            # 当前行中所有非空单元格内容（去除空白）；用竖线拼接作为一行，类似 CSV
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))

    # 合并所有内容，段落和表格行间用双换行分隔，然后清洗文本格式
    text = _clean_text("\n\n".join(parts))
    # 如果没有有效内容，则认为文档为空
    if not text:
        raise EmptyDocumentError(f"DOCX '{path.name}' appears empty.")
    
    # 构建并返回解析后的文档对象
    return ParsedDocument(
        text=text,
        filename=path.name,
        file_type="docx",
        metadata={"source": path.name},
    )

def _parse_plain(path: Path, file_type: str) -> ParsedDocument:
    raw = path.read_text(encoding="utf-8", errors="replace")
    text = _clean_text(raw)
    if not text:
        raise EmptyDocumentError(f"{file_type.upper()} '{path.name}' is empty.")
    return ParsedDocument(
        text=text,
        filename=path.name,
        file_type=file_type,
        metadata={"source": path.name},
    )

def parse_document(path: str | Path) -> ParsedDocument:
    """
    根据文件路径自动识别文档类型并解析，返回统一的 ParsedDocument 对象。

    支持的格式包括 PDF、DOCX、Markdown 和纯文本。
    - PDF (.pdf)    : 用 _parse_pdf 处理
    - DOCX (.docx)  : 用 _parse_docx 处理
    - Markdown (.md): 当作文本处理
    - 其它           : 当作纯文本(txt)处理

    若路径不存在、或格式不被支持，则抛出相应异常。
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    # 获取文件后缀，统一为小写
    suffix = path.suffix.lower()

    # 检查后缀是否支持
    if suffix not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFormatError(
            f"Unsupported format '{suffix}'. Supported: {sorted(SUPPORTED_EXTENSIONS)}"
        )

    # 按格式调用对应的解析函数
    if suffix == ".pdf":
        return _parse_pdf(path)
    elif suffix == ".docx":
        return _parse_docx(path)
    elif suffix == ".md":
        return _parse_plain(path, "md")
    # 默认按 txt 处理其它格式（通常为 .txt）
    return _parse_plain(path, "txt")
    