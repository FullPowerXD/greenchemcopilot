from pypdf import PdfReader
from pathlib import Path


class PDFExtractor:
    @staticmethod
    def extract_text(pdf_path: str | Path) -> str:
        reader = PdfReader(str(pdf_path))
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n".join(text_parts)

    @staticmethod
    def extract_text_safe(pdf_path: str | Path) -> str:
        try:
            return PDFExtractor.extract_text(pdf_path)
        except Exception as e:
            return f"[PDF extraction error: {e}]"
