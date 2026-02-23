"""
LLM pipeline for resume parsing.
Supports OpenAI GPT and LLaMA 3 (via Groq or local Ollama).
Falls back gracefully if the primary model fails.
"""

import json
import os
import re


from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# ── Prompt template ──────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert resume parser. Your only job is to extract structured information from resume text and return valid JSON.

RULES:
- Return ONLY a valid JSON object — no markdown fences, no extra text.
- If a field is missing, use null for strings or [] for lists.
- For skills, return a flat list of strings.
- For education and experience, return a list of objects as specified.
- Dates should be kept as-is from the resume (e.g., "May 2020 – Aug 2022").
- Do not invent or guess information not present in the resume.

OUTPUT FORMAT (strict):
{
  "full_name": "string or null",
  "email": "string or null",
  "phone": "string or null",
  "skills": ["skill1", "skill2"],
  "education": [
    {
      "degree": "string",
      "institution": "string",
      "field_of_study": "string or null",
      "start_date": "string or null",
      "end_date": "string or null",
      "gpa": "string or null"
    }
  ],
  "experience": [
    {
      "title": "string",
      "company": "string",
      "location": "string or null",
      "start_date": "string or null",
      "end_date": "string or null",
      "description": "string or null"
    }
  ]
}"""

HUMAN_PROMPT = """Parse the following resume text and extract the structured information:

<resume>
{resume_text}
</resume>

Return only the JSON object."""


def _build_prompt() -> ChatPromptTemplate:
    # Escape literal JSON braces so ChatPromptTemplate doesn't treat them as variables.
    safe_system_prompt = SYSTEM_PROMPT.replace("{", "{{").replace("}", "}}")
    return ChatPromptTemplate.from_messages([
        ("system", safe_system_prompt),
        ("human", HUMAN_PROMPT),
    ])


# ── JSON cleanup ──────────────────────────────────────────────────────────────

def _clean_json_output(raw: str) -> dict:
    """Strip markdown fences and parse JSON from LLM output."""
    text = raw.strip()
    # Remove ```json ... ``` or ``` ... ```
    text = re.sub(r'^```(?:json)?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find JSON object in the string
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            return json.loads(match.group())
        raise ValueError(f"Could not parse JSON from LLM output:\n{raw[:500]}")


# ── Model loaders ─────────────────────────────────────────────────────────────

def _load_openai_llm():
    """Load OpenAI GPT model via LangChain."""
    from langchain_openai import ChatOpenAI
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError("OPENAI_API_KEY not set in environment.")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return ChatOpenAI(model=model, temperature=0, api_key=api_key)


def _get_groq_model_candidates() -> list[str]:
    """
    Ordered Groq model candidates.
    First priority: LLAMA_MODEL env value.
    Then known-safe defaults (including replacements for deprecated llama3-8b-8192).
    """
    candidates: list[str] = []
    env_model = os.getenv("LLAMA_MODEL", "").strip()
    if env_model:
        candidates.append(env_model)

    defaults = [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "meta-llama/llama-4-scout-17b-16e-instruct",
    ]
    for model in defaults:
        if model not in candidates:
            candidates.append(model)
    return candidates


def _load_llama_llm():
    """
    Load LLaMA 3 via Groq API (fast, free tier available).
    Falls back to Ollama if GROQ_API_KEY is not set.
    """
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key:
        from langchain_groq import ChatGroq
        return "groq", ChatGroq, _get_groq_model_candidates(), groq_key
    else:
        # Try local Ollama
        from langchain_ollama import ChatOllama
        model = os.getenv("OLLAMA_MODEL", "llama3")
        return "ollama", ChatOllama, [model], None


def _normalize_error(model_name: str, err: Exception) -> str:
    text = str(err)
    if model_name == "openai" and "insufficient_quota" in text:
        return (
            "openai: quota exceeded (insufficient_quota). "
            "Add billing/credits, or choose LLaMA/Groq in sidebar."
        )
    if "model_decommissioned" in text:
        return (
            f"{model_name}: selected model is decommissioned. "
            "Set LLAMA_MODEL to a supported Groq model."
        )
    return f"{model_name}: {text}"


# ── Main pipeline ─────────────────────────────────────────────────────────────

def parse_resume(
    resume_text: str,
    preferred_model: str = "openai",
) -> tuple[dict, str]:
    """
    Run the LLM pipeline to extract structured data from resume text.

    Args:
        resume_text: Raw text extracted from the resume file.
        preferred_model: 'openai' or 'llama'. Will fall back to the other on failure.

    Returns:
        (parsed_dict, model_used)
    """
    prompt = _build_prompt()
    parser = StrOutputParser()
    errors = []

    model_order = (
        [("openai", _load_openai_llm), ("llama", _load_llama_llm)]
        if preferred_model == "openai"
        else [("llama", _load_llama_llm), ("openai", _load_openai_llm)]
    )

    for model_name, loader in model_order:
        try:
            if model_name == "llama":
                backend, model_cls, model_candidates, key = loader()
                last_err = None
                for candidate in model_candidates:
                    try:
                        if backend == "groq":
                            llm = model_cls(model=candidate, temperature=0, api_key=key)
                        else:
                            llm = model_cls(model=candidate, temperature=0)
                        chain = prompt | llm | parser
                        raw_output = chain.invoke({"resume_text": resume_text[:8000]})
                        result = _clean_json_output(raw_output)
                        return result, f"{model_name}:{candidate}"
                    except Exception as e:
                        last_err = e
                        continue
                if last_err is not None:
                    raise last_err
                raise RuntimeError("No LLaMA model candidates available.")
            else:
                llm = loader()
                chain = prompt | llm | parser
                raw_output = chain.invoke({"resume_text": resume_text[:8000]})  # token safety
                result = _clean_json_output(raw_output)
                return result, model_name
        except Exception as e:
            errors.append(_normalize_error(model_name, e))
            continue

    raise RuntimeError(
        "Both models failed to parse the resume.\n" + "\n".join(errors)
    )
