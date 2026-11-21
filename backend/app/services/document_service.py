import io
import logging
from typing import Optional
import pdfplumber
import docx

logger = logging.getLogger(__name__)

class DocumentService:
    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> str:
        text_content = []
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page_idx, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
                    if len(text_content) > 50:  # limit to 50 pages for flashcard creation
                        break
            return "\n\n".join(text_content).strip()
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}")
            raise ValueError(f"Could not parse PDF document: {e}")

    @staticmethod
    def extract_text_from_docx(file_bytes: bytes) -> str:
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            text_content = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n\n".join(text_content).strip()
        except Exception as e:
            logger.error(f"Error parsing DOCX: {e}")
            raise ValueError(f"Could not parse Word document: {e}")

    @classmethod
    def extract_text(cls, filename: str, file_bytes: bytes) -> str:
        ext = filename.lower().split(".")[-1]
        if ext == "pdf":
            return cls.extract_text_from_pdf(file_bytes)
        elif ext in ["docx", "doc"]:
            return cls.extract_text_from_docx(file_bytes)
        elif ext in ["txt", "md"]:
            return file_bytes.decode("utf-8", errors="ignore")
        else:
            raise ValueError(f"Unsupported file format: {ext}. Please upload PDF, DOCX, or TXT.")

document_service = DocumentService()
