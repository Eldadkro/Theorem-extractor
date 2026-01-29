from typing import List, Dict, TYPE_CHECKING

if TYPE_CHECKING:
    from ollama_client import OllamaClient

class TheoremExtractor:
    def __init__(self, ollama_client: 'OllamaClient'):
        self.ollama = ollama_client

    def extract(self, section_content: str, chapter: int) -> List[Dict]:
        """
        Extract theorems/lemmas/definitions/propositions from section content.

        Args:
            section_content: Markdown content of a chapter
            chapter: Chapter number

        Returns:
            List of extracted theorems with type, number, and content
        """
        prompt = r"""You are an expert mathematician. Extract all mathematical environments (Theorem, Lemma, Definition, Proposition, Corollary) from the following Markdown text.

Rules:
1. Extract ONLY: theorem, lemma, definition, proposition, corollary.
2. Remove ALL proofs and content following the statement.
3. Preserve LaTeX math blocks ($$, $, \(, \[, etc.) exactly as they appear in the source.
4. Return ONLY a valid JSON array of objects with keys: "type", "number", "content".
5. If no environments are found, return [].

Text:
{content}

Example Output:
[
    {{"type": "theorem", "number": "1.2", "content": "Let $G$ be a group..."}}
]""".format(content=section_content[:12000])
    
        result = self.ollama.generate(prompt, max_tokens=4096)
        
        try:
            return self._parse_extraction(result, chapter)
        except Exception as e:
            print(f"⚠ Warning: Failed to parse extraction for chapter {chapter}: {str(e)}")
            return []

    def _parse_extraction(self, extraction: str, chapter: int) -> List[Dict]:
        """
        Parse the extraction output into structured format.

        Args:
            extraction: Raw extraction text from Ollama
            chapter: Chapter number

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