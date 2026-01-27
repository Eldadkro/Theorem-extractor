# Agent Development Guide - Theorem Extractor

This document provides essential information for agentic coding assistants working on the Theorem-extractor repository.

## 1. Commands

### Environment Setup
- **Prerequisites**:
  - Python 3.8 or higher.
  - [Ollama](https://ollama.ai/) installed and running locally.
  - A text-based PDF file (scanned images are not supported).
- **Install dependencies**: `pip install -r requirements.txt`
- **Ollama Setup**: Ensure Ollama is installed and the model is pulled: `ollama pull glm-4.7-flash:q4_K_M`
- **Verify Setup**: Run the verification suite to check imports, connections, and structure:
  ```bash
  python test_setup.py
  ```

### Execution
- **Run Pipeline**: Executes the full PDF-to-LaTeX workflow:
  ```bash
  python pipeline.py
  ```
- **Single Test**: The project currently uses `test_setup.py` for verification. To run specific checks, you can use:
  ```bash
  python -c "from test_setup import test_imports; test_imports()"
  ```

## 2. Code Style Guidelines

### General Principles
- **Python Version**: Target Python 3.8+.
- **Formatting**: Adhere to PEP 8 standards. Use 4 spaces for indentation.
- **Naming Conventions**:
  - **Classes**: `PascalCase` (e.g., `OllamaClient`, `ProcessorPipeline`).
  - **Functions/Methods**: `snake_case` (e.g., `extract_json`, `_parse_extraction`).
  - **Variables/Constants**: `snake_case` for variables, `UPPER_SNAKE_CASE` for global constants.
  - **Private Members**: Prefix with a single underscore (e.g., `_ensure_server_running`).

### Imports
- Group imports in the following order:
  1. Standard library imports.
  2. Related third-party imports (e.g., `ollama`, `pypdf`).
  3. Local application/library-specific imports.
- Use absolute imports for local modules (e.g., `from agents.pdf_parser import PdfParser`).

### Type Hinting
- Use type hints for all function signatures and complex variables.
- Import types from the `typing` module (e.g., `List`, `Dict`, `Optional`).
- **Forward References**: When referencing a class within the same module or a class that would cause circular imports, use string literals (e.g., `client: 'OllamaClient'`).

### LSP and Development Environment
- The project is designed to be LSP-friendly. If you see "undefined" errors for types in string literals, ensure you've documented the dependency in the docstring or comments.
- **Dependency Management**: New dependencies MUST be added to `requirements.txt`.

### Error Handling
- Use `try...except` blocks for operations that can fail, especially I/O and API calls.
- **LLM Calls**: Use the `OllamaClient` wrapper which implements retry logic with exponential backoff.
- **JSON Parsing**: Implement fallback strategies for parsing LLM output (see `ollama_client.py`).
- **Fatal Errors**: Exit with `sys.exit(1)` in the main orchestrator for unrecoverable failures.

### Documentation
- Provide docstrings for all public classes and methods.
- Use clear, descriptive language explaining arguments, return types, and potential exceptions.

## 3. Architecture & Project Structure

The project follows an agent-based architecture:

- **`pipeline.py`**: The central orchestrator that manages the flow between different agents. It handles the sequential execution: PDF parsing -> Section splitting -> Theorem extraction (per section) -> LaTeX formatting -> File writing. It also tracks performance metrics and reports progress to the terminal.
- **`agents/`**: Contains specialized components:
  - `pdf_parser.py`: Uses `pypdf` to extract raw text, preserving paragraph structure for downstream agents.
  - `section_splitter.py`: Identifies semantic boundaries (Chapters/Sections) using LLM-assisted pattern matching.
  - `theorem_extractor.py`: Uses LLM to extract math environments (theorems, lemmas, etc.) while strictly removing proofs.
  - `latex_formatter.py`: Transforms structured data into LaTeX environments with appropriate numbering.
  - `file_writer.py`: Manages the output directory and saves generated `.tex` files.
- **`ollama_client.py`**: Robust wrapper for the Ollama API.
- **`config.py`**: Centralized configuration for models, paths, and retry settings.

## 4. Configuration

All configurable parameters should reside in `config.py`. Avoid hardcoding paths or model names within the agents.

```python
OLLAMA_MODEL = "glm-4.7-flash:q4_K_M"
INPUT_PATH = "input/book.pdf"
MAX_RETRIES = 3
```

## 5. LaTeX & Mathematical Content

- **Proof Removal**: The system is designed to exclude proofs. Ensure `theorem_extractor.py` and its prompts strictly enforce this. Proofs are often lengthy and can distract from the core theorems being extracted.
- **Environments**: Support standard LaTeX environments: `theorem`, `lemma`, `definition`, `proposition`, and `corollary`. Each environment should be clearly marked in the output.
- **Numbering**: Maintain continuity using `\numberwithin{theorem}{section}` where applicable. This ensures that theorems are numbered according to their section (e.g., Theorem 1.1, 1.2).
- **Preamble**: The `main.tex` file serves as the template. Ensure any new LaTeX packages required for formatting (like `amsmath`, `amssymb`, or `amsthm`) are added there.

## 6. Development Workflow

1. **Understand**: Read `README.md` and `SETUP.md` for context.
2. **Verify**: Always run `python test_setup.py` after changing dependencies or core infrastructure.
3. **Implement**: Add logic to the relevant agent in `agents/`.
4. **Self-Verification**:
   - Write small scripts to test individual agents (e.g., parsing a specific page).
   - Use `OllamaClient.extract_json` to ensure structured data is returned.
5. **Test**: Run the pipeline with a sample PDF to verify end-to-end functionality.
6. **Contribute**: Ensure all new files have proper documentation and follow naming conventions.

## 7. Troubleshooting Common Agent Issues

## 7. Troubleshooting Common Agent Issues

### JSON Parsing Failures
If the LLM fails to return valid JSON, check the `_parse_json` method in `ollama_client.py`. It uses multiple strategies:
- Direct `json.loads`.
- Markdown code block extraction (```json ... ```).
- Greedy search for `[` and `]` or `{` and `}`.

### Modifying Prompts
- Prompts are the primary way to control agent behavior.
- They are located directly within the agent classes (e.g., `TheoremExtractor.extract`).
- Use triple-quoted strings for readability.
- Always include an example of the expected output format in the prompt to guide the LLM.

### Adding New Agents
1. Create a new file in `agents/`.
2. Implement a class that encapsulates the agent's logic.
3. Pass the `OllamaClient` instance if LLM access is needed.
4. Update `pipeline.py` to integrate the new agent into the workflow.
5. Add appropriate imports in `test_setup.py` to ensure it's included in the verification.

## 8. Best Practices for Agentic Development

- **Context Management**: When sending text to the LLM, prefer smaller, semantic chunks (like sections or pages) rather than the entire document. This improves extraction accuracy and stays within token limits.
- **Prompt Engineering**: Be explicit about output formats (e.g., "Return ONLY valid JSON"). Use few-shot examples in prompts if the LLM struggles with specific mathematical notations.
- **Local Model Awareness**: The project currently uses `glm-4.7-flash:q4_K_M`. When testing changes, ensure you are testing against this specific model via Ollama to maintain consistency.
- **Deterministic Output**: Use the `seed` parameter in `OllamaClient` (already implemented) to help stabilize outputs during debugging.
- **Idempotency**: Agents should be designed so that re-running them on the same input produces consistent output. The `file_writer.py` handles overwriting, so ensure no partial or corrupted files are left behind on failure.
- **Logging vs Printing**: While the current implementation uses `print()` for terminal visibility, for long-running processes or debugging, consider utilizing the `logging` module if the project scales.
