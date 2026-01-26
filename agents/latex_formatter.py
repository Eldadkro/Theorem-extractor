from typing import List, Dict


def format_latex(terms: List[Dict], chapter: int, section_num: int) -> str:
    """
    Format extracted terms into LaTeX document in their original order.

    Args:
        terms: List of extracted terms with type, number, content
        chapter: Chapter number
        section_num: Section number

    Returns:
        Complete formatted LaTeX document
    """
    # Build term content in original order
    content_blocks = []
    for term in terms:
        formatted_term = _format_term(term)
        if formatted_term:
            content_blocks.append(formatted_term)

    all_content = "\n\n".join(content_blocks)

    # Build LaTeX document
    latex = f"""\\documentclass[12pt]{{book}}

\\usepackage{{amsmath}}
\\usepackage{{amssymb}}
\\usepackage{{amsthm}}
\\usepackage{{geometry}}
\\usepackage{{hyperref}}
\\usepackage{{tocloft}}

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

\\theoremstyle{{plain}}
\\newtheorem{{theorem}}[section]{{Theorem}}
\\newtheorem{{lemma}}[section]{{Lemma}}
\\newtheorem{{proposition}}[section]{{Proposition}}
\\newtheorem{{definition}}[section]{{Definition}}
\\newtheorem{{corollary}}[section]{{Corollary}}

\\tableofcontents[hideallsubsections]

{all_content}

\\end{{document}}
"""

    return latex


def _format_term(term: Dict) -> str:
    """
    Format a single term for LaTeX.

    Args:
        term: Term dictionary with type, number, content

    Returns:
        Formatted LaTeX content for the term
    """
    env_type = term.get("type", "theorem")
    number = term.get("number", "")
    term_content = term.get("content", "")

    if not term_content:
        return ""

    # Clean up content
    term_content = term_content.replace("\\n", "\n")
    term_content = term_content.replace("\\begin", "\\begin{")
    term_content = term_content.replace("\\end", "\\end{")

    env_name = env_type
    # Use theorem environment for logic-related terms if they share the counter
    if env_type in ["theorem", "lemma", "proposition", "corollary"]:
        # Note: In the preamble we defined them separately,
        # but often they share numbering. The previous code mapped them to "theorem".
        # Keeping that logic if that's what was intended for numbering.
        env_name = "theorem"

    if number:
        return f"\\begin{{{env_name}}}[{number}]\n{term_content}\n\\end{{{env_name}}}"
    else:
        return f"\\begin{{{env_name}}}\n{term_content}\n\\end{{{env_name}}}"
