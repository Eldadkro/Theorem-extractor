from typing import List, Tuple


class PdfParser:
    def __init__(self, input_path: str):
        self.input_path = input_path
        self.pdf_text = []

    def parse(self) -> List[Tuple[int, str]]:
        """
        Extract text from PDF while preserving structure.

        Args:
            input_path: Path to the PDF file

        Returns:
            List of tuples (page_number, page_text)

        Raises:
            FileNotFoundError: If PDF doesn't exist
            Exception: If PDF parsing fails
        """
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ImportError("pypdf is required. Install with: pip install pypdf")

        try:
            reader = PdfReader(self.input_path)
            total_pages = len(reader.pages)

            for page_num in range(total_pages):
                page = reader.pages[page_num]
                text = page.extract_text()

                if text and text.strip():
                    self.pdf_text.append((page_num + 1, text))

            print(
                f"✓ Parsed PDF: {total_pages} total pages, {len(self.pdf_text)} pages with text"
            )
            return self.pdf_text

        except FileNotFoundError:
            raise FileNotFoundError(f"PDF file not found: {self.input_path}")
        except Exception as e:
            raise Exception(f"PDF parsing failed: {str(e)}")
