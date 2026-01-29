import os
import re
from typing import List, Dict
from marker.config.parser import ConfigParser
from marker.models import create_model_dict
from marker.output import text_from_rendered
from config import MARKER_DEVICE

class MarkerAgent:
    """Agent to convert PDF to Markdown and split into chapters using marker."""

    def __init__(self):
        # Marker will use the device specified or detect it
        os.environ["TORCH_DEVICE"] = MARKER_DEVICE
        os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
        print(f"Initializing Marker models on {MARKER_DEVICE}...")
        self.model_dict = create_model_dict()

    def parse_and_split(self, pdf_path: str) -> List[Dict]:
        """
        Convert PDF to Markdown and split into chapters based on # headers.
        
        Returns:
            List of section dictionaries: [{"chapter": int, "content": str}]
        """
        print(f"Converting PDF to Markdown: {pdf_path}")
        
        # Setup config
        config_parser = ConfigParser({"output_format": "markdown"})
        converter_cls = config_parser.get_converter_cls()
        converter = converter_cls(
            config=config_parser.generate_config_dict(),
            artifact_dict=self.model_dict,
            processor_list=config_parser.get_processors(),
            renderer=config_parser.get_renderer(),
            llm_service=config_parser.get_llm_service(),
        )
        
        rendered = converter(pdf_path)
        full_text, _, _ = text_from_rendered(rendered)
        
        if not full_text:
            return []

        # Split by # headers (Chapters)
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
