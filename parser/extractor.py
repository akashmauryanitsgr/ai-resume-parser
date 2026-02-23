"""
High-level extractor: ties together text extraction and LLM parsing.
"""


from parser.utils import extract_text, compute_confidence
from parser.llm_pipeline import parse_resume


def process_resume(
    file_bytes: bytes,
    filename: str,
    preferred_model: str = "openai",
) -> dict:
    """
    Full pipeline: extract text → parse with LLM → add confidence scores.

    Returns a dict with keys:
        - parsed: the structured resume fields
        - confidence: field-level and overall confidence scores
        - model_used: which LLM produced the result
        - raw_text: the extracted plain text (for debugging)
    """
    # Step 1: Extract plain text from the file
    raw_text = extract_text(file_bytes, filename)

    if not raw_text.strip():
        raise ValueError("No text could be extracted from the uploaded file. "
                         "Make sure it's a text-based PDF or DOCX (not a scanned image).")

    # Step 2: Run LLM pipeline
    parsed, model_used = parse_resume(raw_text, preferred_model=preferred_model)

    # Step 3: Compute confidence scores
    confidence = compute_confidence(parsed)

    return {
        "parsed": parsed,
        "confidence": confidence,
        "model_used": model_used,
        "raw_text": raw_text,
    }
