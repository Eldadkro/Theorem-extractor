from typing import List, Dict, Tuple
from ollama_client import OllamaClient

class SectionSplitter:
    def __init__(self, ollama_client: OllamaClient):
        self.ollama = ollama_client

    def split(self, text_chunks: List[Tuple[int, str]]) -> List[Dict]:
        """
        Split PDF text into semantic sections.

        Args:
            text_chunks: List of (page_number, page_text) from pdf_parser

        Returns:
            List of sections with chapter and section numbers

        Raises:
            Exception: If section splitting fails
        """
        all_sections = []

        for page_num, page_text in text_chunks:
            page_section_count = 0

            try:
                sections = self._split_page(page_text, page_num)
                all_sections.extend(sections)
                page_section_count = len(sections)

            except Exception as e:
                print(f"⚠ Warning: Failed to split page {page_num}: {str(e)}")
                continue

        self._add_metadata(all_sections, len(text_chunks))
        return all_sections

    def _split_page(self, page_text: str, page_num: int) -> List[Dict]:
        """
        Split page text into sections using Ollama.

        Args:
            page_text: Text content of a page
            page_num: Page number

        Returns:
            List of sections from this page

        Raises:
            Exception: If Ollama extraction fails
        """
        prompt = f"""Extract chapter and section information from this text. 
    Detect all chapter and section headers. 
    Return ONLY valid JSON array with this structure:
    [
        {{"chapter": 1, "section": 1, "content": "text from previous section to next marker"}}
    ]
    Use the first section for beginning of content.

    Text:
    {page_text[:20000]}

    Handle variations: Chapter 1, 1, 1.2, §1.1, Section 1"""

        result = self.ollama.extract_json(prompt, max_tokens=1024)

        if isinstance(result, dict):
            sections = [result]
        else:
            sections = result

        for section in sections:
            section["page_num"] = page_num

        return sections

    def _add_metadata(self, sections: List[Dict], total_pages: int):
        """
        Add metadata to sections.

        Args:
            sections: List of section dictionaries
            total_pages: Total number of pages in PDF
        """
        print(f"✓ Split into {len(sections)} sections from {total_pages} pages")

        prev_chapter = None
        for section in sections:
            chapter = section.get("chapter")
            section_num = section.get("section")

            if chapter is None and prev_chapter is not None:
                section["chapter"] = prev_chapter

            if prev_chapter is not None and section_num is None:
                section["section"] = prev_chapter.get("next_section", 1)
                if "next_section" in prev_chapter:
                    prev_chapter["next_section"] += 1

            if chapter and isinstance(chapter, dict):
                section["chapter"] = chapter.get("number")
            if isinstance(section_num, dict):
                section["section"] = section_num.get("number")