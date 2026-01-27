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
from agents.marker_agent import MarkerAgent
from agents.theorem_extractor import TheoremExtractor
from agents.file_writer import FileWriter


class ProcessorPipeline:
    """Orchestrates the PDF processing pipeline."""

    def __init__(self):
        self.ollama = OllamaClient(OLLAMA_MODEL)
        self.marker_agent = MarkerAgent()
        self.theorem_extractor = TheoremExtractor(self.ollama)
        self.file_writer = FileWriter(OUTPUT_DIR)

    def run(self):
        """Execute the complete pipeline."""
        start_time = time.time()
        print("=" * 60)
        print("PDF to LaTeX Processor Pipeline (Marker + gemma3)")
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

        # Step 1: Parse and Split PDF with Marker
        print("\n[Step 1] Parsing PDF and splitting into chapters with Marker...")
        chapters = self.marker_agent.parse_and_split(INPUT_PATH)
        steps.append(("PDF parsing & splitting", True))

        if not chapters:
            raise Exception("No chapters extracted from PDF. Check the file and Marker settings.")

        # Step 2: Process each chapter
        print("\n[Step 2] Extracting theorems from chapters...")
        chapters_with_terms = []

        processed_count = 0
        failed_count = 0

        for i, chapter_data in enumerate(chapters, 1):
            chapter_num = chapter_data.get("chapter", i)
            content = chapter_data.get("content", "")

            print(f"\n[Chapter {i}/{len(chapters)}] Processing Chapter {chapter_num}...")

            try:
                terms = self.theorem_extractor.extract(content, chapter_num)
                chapter_data["terms"] = terms
                chapter_data["section"] = 0  # Marker splits by chapter, section not detected yet
                chapters_with_terms.append(chapter_data)

                print(f"  ✓ Extracted {len(terms)} terms")

            except Exception as e:
                print(f"  ✗ Extraction failed: {str(e)}")
                failed_count += 1
                continue

            processed_count += 1

        steps.append(("Term extraction", True))
        steps.append((
            f"Chapter processing: {processed_count} successful, {failed_count} failed",
            failed_count == 0
        ))

        if processed_count == 0:
            raise Exception("No terms extracted. Check PDF content or model configuration.")

        # Step 3: Write LaTeX files
        print(f"\n[Step 3] Writing LaTeX files to {OUTPUT_DIR}/...")
        self.file_writer.write_all(chapters_with_terms)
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