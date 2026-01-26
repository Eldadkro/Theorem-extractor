from typing import List, Dict
import os
from config import OUTPUT_DIR

class FileWriter:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir

    def write_all(self, sections_with_terms: List[Dict]):
        """
        Write LaTeX files for all sections.

        Args:
            sections_with_terms: List of sections with extracted terms
        """
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)

        success_count = 0
        failure_count = 0

        for section_data in sections_with_terms:
            chapter = section_data.get("chapter", 1)
            section_num = section_data.get("section", 1)
            terms = section_data.get("terms", [])
            content = section_data.get("content", "")

            if not content and not terms:
                print(f"⚠ Skipping {chapter}.{section_num}: No content or terms")
                failure_count += 1
                continue

            try:
                filename = f"chap{chapter}_sec{section_num}.tex"
                filepath = os.path.join(self.output_dir, filename)

                _write_section_file(filepath, chapter, section_num, terms, content)

                print(f"✓ Written: {filename}")
                success_count += 1

            except Exception as e:
                print(f"✗ Failed to write {chapter}.{section_num}: {str(e)}")
                failure_count += 1

        print(f"\nSummary: {success_count} written, {failure_count} skipped")

    def write_single(self, filename: str, latex_content: str):
        """
        Write a single LaTeX file.

        Args:
            filename: Name of the output file
            latex_content: LaTeX content to write
        """
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(latex_content)

def _write_section_file(filepath: str, chapter: int, section_num: int, terms: List[Dict], content: str):
    """
    Write single section file.

    Args:
        filepath: Output file path
        chapter: Chapter number
        section_num: Section number
        terms: Extracted terms for this section
        content: Section content (optional)
    """
    try:
        from agents.latex_formatter import format_latex

        if terms:
            latex = format_latex(terms, chapter, section_num)
        else:
            # Include section content even without theorems
            latex = build_empty_section_latex(chapter, section_num, content)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(latex)

    except Exception as e:
        raise Exception(f"Failed to format LaTeX: {str(e)}")

def build_empty_section_latex(chapter: int, section_num: int, content: str) -> str:
    """Build LaTeX for section without extracted terms."""
    return f"""\\documentclass[12pt]{{book}}

\\usepackage{{amsmath}}
\\usepackage{{amssymb}}
\\usepackage{{amsthm}}
\\usepackage{{geometry}}
\\usepackage{{hyperref}}

\\geometry{{
    a4paper,
    margin=1in
}}

\\hypersetup{{
    colorlinks=true,
    linkcolor=blue,
    filecolor=blue,
    citecolor=blue,
    urlcolor=blue,
}}

\\section{{{chapter}.{section_num}}}

{content}

\\end{{document}}
"""