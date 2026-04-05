"""
문서 파서: PDF, TXT, DOCX, XLSX 등
"""

import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import hashlib

from .core import Document, DocumentParser

logger = logging.getLogger(__name__)


class TextDocumentParser(DocumentParser):
    """텍스트 파일 파서"""

    def parse(self, file_path: str, content: bytes) -> Optional[Document]:
        """TXT 파싱"""
        try:
            text = content.decode("utf-8", errors="ignore")
            doc_id = self._generate_id(file_path)

            return Document(
                id=doc_id,
                content=text.strip(),
                filename=Path(file_path).name,
                source="local",
                created_at=datetime.now(),
                metadata={
                    "type": "text",
                    "size": len(content),
                    "path": file_path,
                },
            )
        except Exception as e:
            logger.error(f"Failed to parse text file {file_path}: {e}")
            return None

    def supported_formats(self) -> List[str]:
        return [".txt", ".md", ".log"]

    @staticmethod
    def _generate_id(file_path: str) -> str:
        """파일 경로로 고유 ID 생성"""
        return hashlib.md5(file_path.encode()).hexdigest()


class PDFDocumentParser(DocumentParser):
    """PDF 파일 파서"""

    def __init__(self):
        try:
            import pdfplumber

            self.pdfplumber = pdfplumber
        except ImportError:
            logger.warning("pdfplumber not installed. PDF parsing will fail.")
            self.pdfplumber = None

    def parse(self, file_path: str, content: bytes) -> Optional[Document]:
        """PDF 파싱"""
        if not self.pdfplumber:
            logger.warning("pdfplumber not available")
            return None

        try:
            import io

            pdf_file = io.BytesIO(content)
            text_content = ""

            with self.pdfplumber.open(pdf_file) as pdf:
                for page in pdf.pages:
                    text_content += page.extract_text() + "\n"

            doc_id = TextDocumentParser._generate_id(file_path)

            return Document(
                id=doc_id,
                content=text_content.strip(),
                filename=Path(file_path).name,
                source="local",
                created_at=datetime.now(),
                metadata={
                    "type": "pdf",
                    "size": len(content),
                    "path": file_path,
                },
            )
        except Exception as e:
            logger.error(f"Failed to parse PDF {file_path}: {e}")
            return None

    def supported_formats(self) -> List[str]:
        return [".pdf"]


class DocxDocumentParser(DocumentParser):
    """DOCX 파일 파서"""

    def __init__(self):
        try:
            from docx import Document as DocxDocument

            self.DocxDocument = DocxDocument
        except ImportError:
            logger.warning("python-docx not installed. DOCX parsing will fail.")
            self.DocxDocument = None

    def parse(self, file_path: str, content: bytes) -> Optional[Document]:
        """DOCX 파싱"""
        if not self.DocxDocument:
            logger.warning("python-docx not available")
            return None

        try:
            import io

            docx_file = io.BytesIO(content)
            doc = self.DocxDocument(docx_file)
            text_content = "\n".join([p.text for p in doc.paragraphs])

            doc_id = TextDocumentParser._generate_id(file_path)

            return Document(
                id=doc_id,
                content=text_content.strip(),
                filename=Path(file_path).name,
                source="local",
                created_at=datetime.now(),
                metadata={
                    "type": "docx",
                    "size": len(content),
                    "path": file_path,
                },
            )
        except Exception as e:
            logger.error(f"Failed to parse DOCX {file_path}: {e}")
            return None

    def supported_formats(self) -> List[str]:
        return [".docx"]


class DocumentParserFactory:
    """파서 팩토리"""

    def __init__(self):
        self.parsers = {
            ".txt": TextDocumentParser(),
            ".md": TextDocumentParser(),
            ".log": TextDocumentParser(),
            ".pdf": PDFDocumentParser(),
            ".docx": DocxDocumentParser(),
        }

    def get_parser(self, file_path: str) -> Optional[DocumentParser]:
        """파일 확장자에 맞는 파서 반환"""
        ext = Path(file_path).suffix.lower()
        return self.parsers.get(ext)

    def parse(self, file_path: str, content: bytes) -> Optional[Document]:
        """파일 파싱"""
        parser = self.get_parser(file_path)
        if not parser:
            logger.warning(f"No parser for {file_path}")
            return None

        return parser.parse(file_path, content)

    def supported_formats(self) -> List[str]:
        """지원 형식"""
        return list(self.parsers.keys())
