import sys
from pathlib import Path

# 从 backend/ 目录运行 scripts/test_parser.py 时，把 backend 加入模块搜索路径
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rag.parse import parse_document
def main():
    path = Path(sys.argv[1])
    doc = parse_document(path)
    print(f"✓ {doc.filename} ({doc.file_type})")
    print(f"  chars={len(doc.text)}, pages={doc.page_count}")
    print("--- preview ---")
    print(doc.text[:500])

if __name__ == "__main__":
    main()

"""用法（在 backend/ 目录下）: python scripts/test_parser.py "path/to/file.pdf"
"""