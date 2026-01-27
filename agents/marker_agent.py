import os
import re
from typing import List, Dict
from marker.convert import convert_single_pdf
from marker.models import load_all_models
from config import MARKER_DEVICE

class MarkerAgent:
    """Agent to convert PDF to Markdown and split into chapters using marker."""

    def __init__(self):
        # Marker will use the device specified or detect it
        os.environ["TORCH_DEVICE"] = MARKER_DEVICE
        print(f"Initializing Marker with device: {MARKER_DEVICE}")
        self.model_lst = load_all_models()

    def parse_and_split(self, pdf_path: str) -> List[Dict]:
        """
        Convert PDF to Markdown and split into chapters based on # headers.
        
        Returns:
            List of section dictionaries: [{"chapter": int, "content": str}]
        """
        print(f"Converting PDF to Markdown: {pdf_path}")
        full_text, _, _ = convert_single_pdf(pdf_path, self.model_lst)
        
        if not full_text:
            return []

        # Split by # headers (Chapters)
        # We look for lines starting with # 
        # Pattern: \n#\s+(.*)
        chapters = []
        
        # Split the text by "# " at the beginning of a line
        raw_chapters = re.split(r'\n#\s+', '\n' + full_text)
        
        # The first element might be empty or preamble text before the first #
        preamble = raw_chapters[0].strip()
        if preamble:
            chapters.append({
                "chapter": 0,
                "content": preamble
            })
            
        for i, chapter_content in enumerate(raw_chapters[1:], 1):
            chapters.append({
                "chapter": i,
                "content": chapter_content.strip()
            })
            
        print(f"✓ Split into {len(chapters)} chapters")
        return chapters
