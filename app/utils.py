import re


def parse_questions(text: str):
    """
    Extract structured questions from questionnaire text.

    Supported formats:
    - Question 1: What is ...?
    - Q1: What is ...?
    - 1. What is ...?
    - 1) What is ...?

    Returns:
        List of cleaned question strings
    """

    if not text:
        return []

    text = text.replace("\r\n", "\n").strip()

    questions = []

    # -------- PRIMARY PATTERN --------
    # Matches: Question 1: Something
    pattern_primary = r"Question\s*\d+:\s*(.*)"
    matches = re.findall(pattern_primary, text, flags=re.IGNORECASE)

    if matches:
        questions = [q.strip() for q in matches if q.strip()]
        return questions

    # -------- FALLBACK PATTERN --------
    # Handles Q1:, 1., 1), etc.
    lines = text.split("\n")

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Remove numbering prefix
        line = re.sub(r"^(Q?\d+[\.\):\-]?\s*)", "", line)

        if line:
            questions.append(line)

    return questions


def chunk_text(text: str, max_chunk_size: int = 500):
    """
    Split reference document into semantic chunks.

    Strategy:
    - Split by paragraphs
    - If paragraph too long, split by sentences
    - Remove empty chunks
    """

    if not text:
        return []

    text = text.replace("\r\n", "\n").strip()
    paragraphs = text.split("\n\n")

    chunks = []

    for para in paragraphs:
        para = para.strip()

        if not para:
            continue

        # Small paragraph → keep as is
        if len(para) <= max_chunk_size:
            chunks.append(para)
        else:
            # Split long paragraph into sentences
            sentences = re.split(r'(?<=[.!?]) +', para)

            current_chunk = ""

            for sentence in sentences:
                if len(current_chunk) + len(sentence) <= max_chunk_size:
                    current_chunk += " " + sentence
                else:
                    if current_chunk.strip():
                        chunks.append(current_chunk.strip())
                    current_chunk = sentence

            if current_chunk.strip():
                chunks.append(current_chunk.strip())

    return chunks


def calculate_coverage(answers):
    """
    Calculate coverage metrics:
    - Total questions
    - Answered
    - Not found
    """

    total = len(answers)
    not_found = sum(
        1 for a in answers
        if a.answer and "Not found in references." in a.answer
    )

    answered = total - not_found

    return {
        "total_questions": total,
        "answered": answered,
        "not_found": not_found
    }