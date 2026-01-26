#!/usr/bin/env python3
"""
Main pipeline orchestrator for PDF to LaTeX workflow.
"""

import os
import sys
import time
from datetime import datetime

from config import (
    INPUT_PATH,
    OUTPUT_DIR,
    OLLAMA_MODEL,
)

from ollama_client import OllamaClient
from agents.pdf_parser import PdfParser
from agents.section_splitter import SectionSplitter
from agents.theorem_extractor import TheoremExtractor
from agents.file_writer import FileWriter


class ProcessorPipeline:
    """Orchestrates the PDF processing pipeline."""

    def __init__(self):
        self.ollama = OllamaClient(OLLAMA_MODEL)
        self.pdf_parser = PdfParser(INPUT_PATH)
        self.section_splitter = SectionSplitter(self.ollama)
        self.theorem_extractor = TheoremExtractor(self.ollama)
        self.file_writer = FileWriter(OUTPUT_DIR)

    def run(self):
        """Execute the complete pipeline."""
        start_time = time.time()
        print("=" * 60)
        print("PDF to LaTeX Processor Pipeline")
        print("=" * 60)
        print(f"Model: {OLLAMA_MODEL}")
        print(f"Input: {INPUT_PATH}")
        print(f"Output: {OUTPUT_DIR}")
        print("=" * 60)

        try:
            steps = self._process_full_pipeline()
            self._print_summary(steps, start_time)

        except Exception as e:
            print(f"\n✗ Pipeline failed: {str(e)}")
            sys.exit(1)

    def _process_full_pipeline(self):
        """Process the complete pipeline."""
        steps = []

        # Step 1: Parse PDF
        print("\n[Step 1] Parsing PDF...")
        text_chunks = self.pdf_parser.parse()
        steps.append(("PDF parsing", True))

        if not text_chunks:
            raise Exception("No text extracted from PDF. Check if the file is text-based and readable.")

        # Step 2: Split into sections
        print("\n[Step 2] Splitting into sections...")
        sections = self.section_splitter.split(text_chunks)
        steps.append(("Section splitting", True))

        if not sections:
            raise Exception("No sections found in PDF. Check section markers.")

        # Step 3: Process each section
        print("\n[Step 3] Processing sections...")
        sections_with_terms = []

        processed_count = 0
        failed_count = 0

        for i, section in enumerate(sections, 1):
            chapter = section.get("chapter", 1)
            section_num = section.get("section", i)
            content = section.get("content", "")

            print(f"\n[Section {i}/{len(sections)}] Processing {chapter}.{section_num}...")

            try:
                terms = self.theorem_extractor.extract(content, chapter, section_num)
                section["terms"] = terms
                sections_with_terms.append(section)

                print(f"  ✓ Extracted {len(terms)} terms")

            except Exception as e:
                print(f"  ✗ Extraction failed: {str(e)}")
                failed_count += 1
                continue

            processed_count += 1

        steps.append(("Term extraction", True))
        steps.append((
            f"Section processing: {processed_count} successful, {failed_count} failed",
            failed_count == 0
        ))

        if processed_count == 0:
            raise Exception("No terms extracted. Check PDF content or model configuration.")

        # Step 4: Write LaTeX files
        print(f"\n[Step 4] Writing LaTeX files to {OUTPUT_DIR}/...")
        self.file_writer.write_all(sections_with_terms)
        steps.append(("File writing", True))

        return steps

    def _print_summary(self, steps, start_time):
        """Print pipeline summary."""
        elapsed = time.time() - start_time

        print("\n" + "=" * 60)
        print("Pipeline Complete")
        print("=" * 60)

        print("\nSteps:")
        for step, success in steps:
            status = "✓" if success else "✗"
            print(f"  {status} {step}")

        print(f"\nTime elapsed: {elapsed:.2f} seconds")
        print(f"\nView generated files in: {OUTPUT_DIR}/")

        print("\n" + "=" * 60)


def main():
    """Main entry point."""
    processor = ProcessorPipeline()
    processor.run()


if __name__ == "__main__":
    main()