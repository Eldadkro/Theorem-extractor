#!/usr/bin/env python3
"""
Example usage and tests for the PDF to LaTeX processor.
"""


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    try:
        from config import OLLAMA_MODEL, INPUT_PATH, OUTPUT_DIR
        from ollama_client import OllamaClient
        from agents.pdf_parser import PdfParser
        from agents.section_splitter import SectionSplitter
        from agents.theorem_extractor import TheoremExtractor
        from agents.latex_formatter import format_latex
        from agents.file_writer import FileWriter
        from pipeline import ProcessorPipeline

        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False


def ollama_connection_test():
    """Test Ollama connection."""
    print("\nTesting Ollama connection...")
    try:
        from ollama_client import OllamaClient
        from config import OLLAMA_MODEL

        client = OllamaClient(OLLAMA_MODEL)
        response = client.generate("Say 'Hello from Ollama'", max_tokens=512)
        print(f"✓ Ollama connection successful: {response[:50]}...")
        return True
    except Exception as e:
        print(f"✗ Ollama connection failed: {e}")
        return False


def check_pdf():
    """Check if input PDF exists."""
    print("\nChecking input PDF...")
    try:
        from config import INPUT_PATH
        from pathlib import Path

        if not Path(INPUT_PATH).exists():
            print(f"✗ PDF file not found: {INPUT_PATH}")
            print("  Please place your PDF file at:")
            print("  input/book.pdf")
            return False

        print(f"✓ PDF file found: {INPUT_PATH}")
        return True
    except Exception as e:
        print(f"✗ PDF check failed: {e}")
        return False


def pipeline_structure_check():
    """Check pipeline structure."""
    print("\nChecking pipeline structure...")
    try:
        from pathlib import Path
        import os

        required_files = [
            "config.py",
            "ollama_client.py",
            "pipeline.py",
            "main.tex",
            "requirements.txt",
            "agents/pdf_parser.py",
            "agents/section_splitter.py",
            "agents/theorem_extractor.py",
            "agents/latex_formatter.py",
            "agents/file_writer.py",
        ]

        missing_files = []
        for file_path in required_files:
            if not Path(file_path).exists():
                missing_files.append(file_path)

        if missing_files:
            print(f"✗ Missing files: {missing_files}")
            return False

        print(f"✓ All pipeline files found ({len(required_files)}/10)")
        return True
    except Exception as e:
        print(f"✗ Structure check failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("PDF to LaTeX Processor - Setup Verification")
    print("=" * 60)

    tests = [
        ("Imports", test_imports),
        ("Structure", pipeline_structure_check),
        ("PDF File", check_pdf),
        ("Ollama Connection", ollama_connection_test),
    ]

    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓" if result else "✗"
        print(f"{status} {name}")

    print(f"\n{passed}/{total} tests passed")

    if passed == total:
        print("\n" + "=" * 60)
        print("setup Complete!")
        print("=" * 60)
        print("\nRun the pipeline:")
        print("  python pipeline.py")
        return 0
    else:
        print("\nFix the failing tests before running the pipeline.")
        return 1


if __name__ == "__main__":
    exit(main())
