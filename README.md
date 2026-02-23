# AI Resume Parser

Small Streamlit app that parses PDF/DOCX resumes into structured JSON.

It extracts:
- full name
- email
- phone
- skills
- education
- experience

It also returns simple confidence scores per section.

## Stack
- Python
- Streamlit
- LangChain
- OpenAI or Groq (and optional Ollama fallback)

## Run locally

```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Open `http://localhost:8501`.

## Environment variables

Required: at least one provider.

```env
OPENAI_API_KEY=...
GROQ_API_KEY=...
OPENAI_MODEL=gpt-4o-mini
LLAMA_MODEL=llama-3.1-8b-instant
OLLAMA_MODEL=llama3
```

Notes:
- If `OPENAI_API_KEY` is missing or out of quota, app falls back to LLaMA path.
- If Groq model from `LLAMA_MODEL` fails, the app tries known fallback models.
- You can also paste keys directly in the sidebar.

## File layout

```text
app.py
parser/
  extractor.py
  llm_pipeline.py
  utils.py
requirements.txt
.env.example
```

## Common issues

`insufficient_quota` (OpenAI):
- billing/credits check karo in OpenAI dashboard
- project/key mismatch na ho

`model_decommissioned` (Groq):
- `LLAMA_MODEL` update karo
- recommended default already set: `llama-3.1-8b-instant`

No text extracted from file:
- scanned image PDF pe OCR nahi hai
- text-based PDF/DOCX try karo

## License

MIT
