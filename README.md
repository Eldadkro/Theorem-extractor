# PDF to LaTeX Processor Pipeline

This agentic workflow transforms a PDF file into individual LaTeX files, extracting all theorems, lemmas, definitions, propositions, and corollaries without their proofs.

# Note of caution

This doesn't work yet for my test case and needs some improvements.

## Features

- **Automatic PDF Parsing**: Extracts text from text-based PDF files
- **Section Detection**: Identifies chapters and sections using AI
- **Theorem Extraction**: Finds all mathematical statements with their numbers
- **Proof Removal**: Automatically excludes proofs from the output
- **LaTeX Formatting**: Creates properly formatted LaTeX documents for each section
- **Numbered Environments**: Uses math-environment numbering that preserves book continuity
- **Context Isolation**: Each section is processed independently for fresh contexts
- **Error Handling**: Retry logic and error reporting for failed extractions

## Project Structure

```
project/
├── input/
│   └── book.pdf               # Your PDF input
├── output/
│   ├── chap1_sec1.tex
│   ├── chap1_sec2.tex
│   └── ...                    # Generated LaTeX files
├── main.tex                   # LaTeX template
├── config.py                  # Configuration
├── ollama_client.py           # Ollama wrapper
├── pipeline.py                # Main orchestrator
├── agents/
│   ├── __init__.py
│   ├── pdf_parser.py          # PDF text extraction
│   ├── section_splitter.py    # Section boundary detection
│   ├── theorem_extractor.py   # Theorem/lemma/etc. extraction
│   ├── latex_formatter.py     # LaTeX document formatting
│   └── file_writer.py         # Output file writing
└── requirements.txt           # Python dependencies
```

## Prerequisites

1. **Python 3.8+**
2. **Ollama** installed and running:
   - Download from https://ollama.ai
   - Pull the model: `ollama pull glm-4.7-flash:q4_K_M`
3. **Text-based PDF** (not scanned images)

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure your PDF file is placed in `input/book.pdf`

## Usage

### Run the Pipeline

```bash
python pipeline.py
```

The pipeline will:
1. Parse the PDF and extract text
2. Split content into semantic sections
3. Extract all theorems, lemmas, definitions, propositions, and corollaries
4. Format each section into a standalone LaTeX file
5. Print progress and summary to terminal

### Expected Output

After running, you'll find LaTeX files in the `output/` directory:

```
output/
├── chap1_sec1.tex   # Chapter 1, Section 1 content
├── chap1_sec2.tex   # Chapter 1, Section 2 content
└── ...
```

Each file contains:
- Preamble with necessary packages
- Numbered theorem/lemma/proposition/definition/corollary environments
- Table of contents for the section
- Extracted theorems without proofs

## Configuration

Edit `config.py` to customize:

```python
OLLAMA_MODEL = "glm-4.7-flash:q4_K_M"  # Ollama model to use
INPUT_PATH = "input/book.pdf"         # Input PDF location
OUTPUT_DIR = "output"                 # Output directory path
MAX_RETRIES = 3                       # Extraction retry attempts
RETRY_DELAY = 2                       # Delay between retries (seconds)
```

## Pipeline Agents

### 1. PDF Parser Agent
Extracts text from PDF files using `pypdf`, preserving paragraph structure.

### 2. Section Splitter Agent
Analyzes text to identify chapter and section boundaries using Ollama. Uses fresh context for each page.

### 3. Theorem Extractor Agent
Identifies mathematical statements and extracts them using Ollama. Removes all proof content.

### 4. LaTeX Formatter Agent
Converts extracted terms into properly formatted LaTeX with numbered environments.

### 5. File Writer Agent
Writes individual LaTeX files, creating directory structure as needed.

## Math Environment Numbering

The system uses `\numberwithin{theorem}{section}` to maintain numbering continuity:
- Theorem 1 in Chapter 1, Section 1
- Theorem 2 in Chapter 1, Section 2 (continues from previous theorem)
- Theorem 1 in Chapter 2, Section 1 (restarts within section)

## Error Handling

- **API Errors**: Automatically retries failed operations 3 times
- **Section Failures**: Skips problematic sections and continues processing
- **Empty Content**: Logs warning and skips sections with no content or terms
- **Type Errors**: Provides clear error messages and progress updates

## Troubleshooting

### Common Issues

**"pypdf module not found"**
- Install with: `pip install pypdf`

**"ollama not found"**
- Install Ollama from https://ollama.ai
- Ensure Ollama is running in the background

**"Model not found"**
- Pull the model: `ollama pull glm-4.7-flash:q4_K_M`

**"No text extracted from PDF"**
- Ensure PDF is text-based (not scanned)
- Try opening the PDF in a PDF reader to verify text extraction works

**"No sections found"**
- Check PDF for chapter/section markers
- Adjust section detection prompts in `section_splitter.py`

**"No terms extracted"**
- Use the correct Ollama model
- Check that `INPUT_PATH` points to your PDF
- Ensure Ollama server is accessible

## Customization

### Add New Math Term Types

Edit `latex_formatter.py` to add new environment types:

```python
# Add to format_latex
new_environment = [t for t in terms if t.get("type") == "new_type"]
new_content = _format_environment("new_type", new_environment)

# Add to LaTeX document
latex += f"\n\n{new_content}"
```

### Extract Other Content

Modify `theorem_extractor.py` to extract additional content types by adjusting the extraction prompt.

## Performance

Processing time depends on:
- PDF size (number of pages)
- Number of sections in the document
- Network latency to Ollama
- Complexity of mathematical notation in PDF

Typical performance:
- 50-page PDF: ~10-15 minutes
- 100-page PDF: ~20-30 minutes

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Note 

This project was vibe coded with gemini 3 flash and a local glm-4.7-flash:q4_K_M model.
