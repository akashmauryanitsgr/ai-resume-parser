"""
Utility functions for text extraction from PDF and DOCX files.
"""

import re
import io



def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using pypdf."""
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text.strip())
        return "\n\n".join(pages)
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {e}")


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text from DOCX bytes using python-docx."""
    try:
        import docx
        doc = docx.Document(io.BytesIO(file_bytes))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)
    except Exception as e:
        raise ValueError(f"Failed to extract text from DOCX: {e}")


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Route to appropriate extractor based on file extension."""
    filename_lower = filename.lower()
    if filename_lower.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif filename_lower.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {filename}. Please upload PDF or DOCX.")


def validate_email(email: str) -> bool:
    """Basic email validation."""
    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip())) if email else False


def validate_phone(phone: str) -> bool:
    """Basic phone number validation — checks for 7–15 digits."""
    digits = re.sub(r'\D', '', phone)
    return 7 <= len(digits) <= 15 if phone else False


def compute_confidence(parsed: dict) -> dict:
    """
    Assign a simple confidence score (0–1) to each top-level field
    based on presence and basic validation.
    """
    scores = {}

    # Name: present and at least two words
    name = parsed.get("full_name", "")
    scores["full_name"] = 1.0 if (name and len(name.split()) >= 2) else (0.5 if name else 0.0)

    # Email
    email = parsed.get("email", "")
    scores["email"] = 1.0 if validate_email(email) else (0.3 if email else 0.0)

    # Phone
    phone = parsed.get("phone", "")
    scores["phone"] = 1.0 if validate_phone(phone) else (0.3 if phone else 0.0)

    # Skills: list with items
    skills = parsed.get("skills", [])
    scores["skills"] = min(1.0, len(skills) / 5) if isinstance(skills, list) else 0.0

    # Education: list with structured entries
    education = parsed.get("education", [])
    scores["education"] = 1.0 if (isinstance(education, list) and len(education) > 0) else 0.0

    # Experience: list with structured entries
    experience = parsed.get("experience", [])
    scores["experience"] = 1.0 if (isinstance(experience, list) and len(experience) > 0) else 0.0

    overall = round(sum(scores.values()) / len(scores), 2)
    return {"field_scores": scores, "overall": overall}
