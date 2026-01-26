from typing import List, Dict

class TheoremExtractor:
    def __init__(self, ollama_client: 'OllamaClient'):
        self.ollama = ollama_client

    def extract(self, section_content: str, chapter: int, section_num: int) -> List[Dict]:
        """
        Extract theorems/lemmas/definitions/propositions from section content.

        Args:
            section_content: Text content of a section
            chapter: Chapter number
            section_num: Section number

        Returns:
            List of extracted theorems with type, number, and content

        Raises:
            Exception: If extraction fails
        """
        prompt = f"""Extract all theorem, lemma, definition, proposition, and corollary from this text.
    Remove ALL proofs and proof content.
    Return ONLY valid JSON array with this structure:
    [
        {{"type": "theorem", "number": 1, "content": "theorem statement"}}
    ]

    Text:
    {section_content[:8000]}

    Handle variations in naming and formatting. Be precise about not including proofs.

    Handle variations: Theorem 1.1, Theorem (1), Lemma (2), Definition 3, Proposition 4.1, etc.
    Only extract definitions, theorem/lemmas/propositions.
    Do NOT include proofs."""
    
        result = self.ollama.generate(prompt, max_tokens=2048)
        
        try:
            return self._parse_extraction(result, chapter, section_num)
        except Exception as e:
            print(f"⚠ Warning: Failed to parse extraction for {chapter}.{section_num}: {str(e)}")
            return []

    def _parse_extraction(self, extraction: str, chapter: int, section_num: int) -> List[Dict]:
        """
        Parse the extraction output into structured format.

        Args:
            extraction: Raw extraction text from Ollama
            chapter: Chapter number
            section_num: Section number

        Returns:
            List of theorem items with type, number, and content
        """
        import json
        
        # Try to extract JSON from markdown code blocks
        if "```" in extraction:
            start = extraction.find("```json")
            if start == -1:
                start = extraction.find("```")
            if start != -1:
                end = extraction.find("```", start + 3)
                if end != -1:
                    extraction = extraction[start + 3:end].strip()

        try:
            return json.loads(extraction)
        except json.JSONDecodeError:
            pass

        # Try to find array in text
        if "[{" in extraction:
            start = extraction.find("[{")
            end = extraction.rfind("]")
            if start != -1 and end != start + 1:
                extraction = extraction[start:end + 1]

        try:
            return json.loads(extraction)
        except json.JSONDecodeError as e:
            # Return empty if parsing fails
            return []

    def remove_proofs(self, text: str) -> str:
        """
        Remove proof content from text.

        Args:
            text: Text that might contain proofs

        Returns:
            Text with proofs removed
        """
        import re

        # Pattern to match proofs
        proof_patterns = [
            r'\n\s*Proof\.[^\n]*',
            r'\n\s*Proof\.:[^\n]*',
            r'\n\s*Proof\s*:[^\n]*',
            r'∎\s*',
            r'\\qedsymbol\s*',
            r'\s*□\s*',
            r'\s*QED\s*',
        ]

        for pattern in proof_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)

        return text.strip()