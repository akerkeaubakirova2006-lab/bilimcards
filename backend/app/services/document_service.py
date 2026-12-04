import io
import logging
import pdfplumber
import docx

logger = logging.getLogger(__name__)


class DocumentService:
    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> str:
        text_content = []
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages[:50]:  # limit to 50 pages for flashcard creation
                    page_text = page.extract_text() or ""
                    if not page_text.strip():
                        # Fallback to extracting table cells if page text is empty
                        tables = page.extract_tables() or []
                        table_lines = []
                        for table in tables:
                            for row in table:
                                cells = [c.strip() for c in row if c and c.strip()]
                                if cells:
                                    table_lines.append(" — ".join(cells))
                        page_text = "\n".join(table_lines)
                    if page_text.strip():
                        text_content.append(page_text.strip())
            return "\n\n".join(text_content).strip()
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}")
            raise ValueError(f"Не удалось прочитать PDF-документ: {e}")

    @staticmethod
    def extract_text_from_docx(file_bytes: bytes) -> str:
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if cells:
                        parts.append(" — ".join(cells))
            return "\n\n".join(parts).strip()
        except Exception as e:
            logger.error(f"Error parsing DOCX: {e}")
            raise ValueError(f"Не удалось прочитать Word-документ: {e}")

    @classmethod
    def extract_text(cls, filename: str, file_bytes: bytes) -> str:
        ext = filename.lower().split(".")[-1] if "." in filename else ""
        if ext == "pdf":
            return cls.extract_text_from_pdf(file_bytes)
        elif ext in ["docx", "doc"]:
            return cls.extract_text_from_docx(file_bytes)
        elif ext in ["txt", "md"]:
            return file_bytes.decode("utf-8", errors="ignore").strip()
        else:
            raise ValueError(f"Неподдерживаемый формат файла: .{ext}. Поддерживаются PDF, DOCX, TXT, MD.")


document_service = DocumentService()
