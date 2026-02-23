"""
AI Resume Parser — Streamlit UI
"""

import json
import os
import sys

import streamlit as st
sys.path.insert(0, os.path.dirname(__file__))

from parser.extractor import process_resume
from dotenv import load_dotenv

load_dotenv()



# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Parser",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ---------- global ---------- */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: #0d0f14;
    color: #e8e6e0;
}

/* ---------- hide streamlit chrome ---------- */
#MainMenu, footer, header { visibility: hidden; }

/* ---------- hero ---------- */
.hero {
    text-align: center;
    padding: 3.5rem 1rem 2rem;
}
.hero-badge {
    display: inline-block;
    background: linear-gradient(135deg, #2a6ef5 0%, #9b4dff 100%);
    color: #fff;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 4px 14px;
    border-radius: 100px;
    margin-bottom: 1.2rem;
}
.hero h1 {
    font-family: 'DM Serif Display', serif;
    font-size: clamp(2.4rem, 5vw, 3.8rem);
    line-height: 1.1;
    margin: 0 0 0.8rem;
    background: linear-gradient(135deg, #ffffff 30%, #8fa4ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero p {
    color: #8e8c88;
    font-size: 1.05rem;
    max-width: 480px;
    margin: 0 auto;
    line-height: 1.6;
}

/* ---------- upload zone ---------- */
.upload-wrapper {
    background: #14171f;
    border: 1.5px dashed #2e3244;
    border-radius: 18px;
    padding: 2.5rem 2rem;
    text-align: center;
    transition: border-color 0.2s;
}
.upload-wrapper:hover { border-color: #4a5cff; }

/* ---------- cards ---------- */
.card {
    background: #14171f;
    border: 1px solid #1f2333;
    border-radius: 16px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
    position: relative;
    overflow: hidden;
}
.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #2a6ef5, #9b4dff);
}
.card-title {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #5a6080;
    margin-bottom: 0.6rem;
}
.card-value {
    font-size: 1.05rem;
    color: #dcd9d3;
    font-weight: 400;
}

/* ---------- skill pills ---------- */
.skills-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 0.5rem;
}
.skill-pill {
    background: #1c2038;
    border: 1px solid #2e3660;
    color: #7ea4ff;
    font-size: 0.82rem;
    font-weight: 500;
    padding: 4px 14px;
    border-radius: 100px;
}

/* ---------- timeline entries ---------- */
.timeline-entry {
    border-left: 2px solid #2a6ef5;
    padding-left: 1.2rem;
    margin-bottom: 1.4rem;
    position: relative;
}
.timeline-entry::before {
    content: '';
    position: absolute;
    left: -5px; top: 4px;
    width: 8px; height: 8px;
    background: #2a6ef5;
    border-radius: 50%;
}
.timeline-title {
    font-size: 0.95rem;
    font-weight: 600;
    color: #e0ddd7;
}
.timeline-sub {
    font-size: 0.84rem;
    color: #5a6080;
    margin: 2px 0 6px;
}
.timeline-body {
    font-size: 0.84rem;
    color: #9995a0;
    line-height: 1.55;
}

/* ---------- confidence bar ---------- */
.conf-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
}
.conf-label {
    font-size: 0.82rem;
    color: #7a7880;
    width: 120px;
    flex-shrink: 0;
    text-transform: capitalize;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.conf-bar-bg {
    flex: 1;
    height: 6px;
    background: #1c2038;
    border-radius: 100px;
    overflow: hidden;
}
.conf-bar-fill {
    height: 100%;
    border-radius: 100px;
    background: linear-gradient(90deg, #2a6ef5, #9b4dff);
}
.conf-pct {
    font-size: 0.78rem;
    color: #5a6080;
    width: 38px;
    text-align: right;
    flex-shrink: 0;
}

/* ---------- model badge ---------- */
.model-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #1a2040;
    border: 1px solid #2a3460;
    color: #7ea4ff;
    font-size: 0.78rem;
    font-weight: 500;
    padding: 4px 12px;
    border-radius: 100px;
}

/* ---------- section headers ---------- */
.section-header {
    font-family: 'DM Serif Display', serif;
    font-size: 1.5rem;
    color: #dcd9d3;
    margin: 0 0 1rem;
}

/* ---------- divider ---------- */
.subtle-divider {
    border: none;
    border-top: 1px solid #1f2333;
    margin: 1.8rem 0;
}

/* ---------- json viewer ---------- */
.json-container {
    background: #0b0d12;
    border: 1px solid #1f2333;
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    font-family: 'JetBrains Mono', 'Fira Code', monospace;
    font-size: 0.8rem;
    line-height: 1.7;
    color: #a8c4ff;
    overflow-x: auto;
    white-space: pre;
}

/* ---------- buttons ---------- */
.stButton > button {
    background: linear-gradient(135deg, #2a6ef5 0%, #7340f5 100%);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 2rem;
    font-size: 0.95rem;
    font-weight: 500;
    font-family: 'DM Sans', sans-serif;
    transition: opacity 0.2s, transform 0.15s;
    width: 100%;
}
.stButton > button:hover {
    opacity: 0.88;
    transform: translateY(-1px);
}

/* ---------- radio / select ---------- */
.stRadio > div { gap: 12px; }
.stSelectbox > div { background: #14171f; }

/* ---------- file uploader overrides ---------- */
[data-testid="stFileUploader"] {
    background: transparent !important;
}
[data-testid="stFileUploader"] section {
    background: #14171f !important;
    border: 1.5px dashed #2e3244 !important;
    border-radius: 16px !important;
}

/* ---------- spinner ---------- */
.stSpinner > div {
    border-top-color: #2a6ef5 !important;
}

/* ---------- overall score ring (text) ---------- */
.score-ring {
    text-align: center;
    padding: 1.2rem;
}
.score-ring .score-val {
    font-family: 'DM Serif Display', serif;
    font-size: 3rem;
    background: linear-gradient(135deg, #2a6ef5, #9b4dff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    display: block;
    line-height: 1;
}
.score-ring .score-label {
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #5a6080;
    margin-top: 4px;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def render_confidence(confidence: dict):
    scores = confidence.get("field_scores", {})
    overall = confidence.get("overall", 0)

    st.markdown(f"""
    <div class="score-ring">
        <span class="score-val">{int(overall * 100)}%</span>
        <span class="score-label">Overall Confidence</span>
    </div>""", unsafe_allow_html=True)

    for field, score in scores.items():
        pct = int(score * 100)
        label = field.replace("_", " ")
        st.markdown(f"""
        <div class="conf-row">
            <span class="conf-label">{label}</span>
            <div class="conf-bar-bg">
                <div class="conf-bar-fill" style="width:{pct}%"></div>
            </div>
            <span class="conf-pct">{pct}%</span>
        </div>""", unsafe_allow_html=True)


def render_skills(skills: list):
    if not skills:
        st.markdown('<p style="color:#5a6080;font-size:0.9rem;">No skills extracted.</p>',
                    unsafe_allow_html=True)
        return
    pills = "".join(f'<span class="skill-pill">{s}</span>' for s in skills)
    st.markdown(f'<div class="skills-grid">{pills}</div>', unsafe_allow_html=True)


def render_timeline(entries: list, fields: dict):
    """fields: mapping of display_key → data_key pairs."""
    if not entries:
        st.markdown('<p style="color:#5a6080;font-size:0.9rem;">No entries found.</p>',
                    unsafe_allow_html=True)
        return
    for entry in entries:
        title = entry.get(fields["title"], "—")
        sub_parts = [entry.get(k) for k in fields.get("sub_keys", []) if entry.get(k)]
        sub = " · ".join(sub_parts)
        date_parts = [entry.get(k) for k in ["start_date", "end_date"] if entry.get(k)]
        dates = " – ".join(date_parts) if date_parts else ""
        body = entry.get(fields.get("body", "description"), "") or ""

        st.markdown(f"""
        <div class="timeline-entry">
            <div class="timeline-title">{title}</div>
            <div class="timeline-sub">{sub}{' · ' + dates if dates else ''}</div>
            {'<div class="timeline-body">' + body + '</div>' if body else ''}
        </div>""", unsafe_allow_html=True)


def render_info_card(label: str, value: str, icon: str = ""):
    val = value if value else '<span style="color:#3a3d50">Not found</span>'
    st.markdown(f"""
    <div class="card">
        <div class="card-title">{icon + ' ' if icon else ''}{label}</div>
        <div class="card-value">{val}</div>
    </div>""", unsafe_allow_html=True)


# ── Main UI ───────────────────────────────────────────────────────────────────

def main():
    # Hero
    st.markdown("""
    <div class="hero">
        <div class="hero-badge">✦ Powered by GPT-4o &amp; LLaMA 3</div>
        <h1>AI Resume Parser</h1>
        <p>Upload a resume and get structured, machine-readable JSON in seconds — with confidence scoring.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Controls ──────────────────────────────────────────────────────────────
    col_upload, col_settings = st.columns([3, 1], gap="large")

    with col_settings:
        st.markdown('<p class="card-title" style="margin-bottom:8px">⚙ Model Preference</p>',
                    unsafe_allow_html=True)
        model_choice = st.radio(
            "",
            options=["OpenAI GPT", "LLaMA 3"],
            index=0,
            label_visibility="collapsed",
        )
        preferred = "openai" if model_choice == "OpenAI GPT" else "llama"

        st.markdown('<hr class="subtle-divider">', unsafe_allow_html=True)
        st.markdown('<p class="card-title">🔑 API Keys</p>', unsafe_allow_html=True)
        openai_key = st.text_input("OpenAI API Key", type="password",
                                   value=os.getenv("OPENAI_API_KEY", ""),
                                   placeholder="sk-...")
        groq_key = st.text_input("Groq API Key (LLaMA 3)", type="password",
                                 value=os.getenv("GROQ_API_KEY", ""),
                                 placeholder="gsk_...")
        if openai_key:
            os.environ["OPENAI_API_KEY"] = openai_key
        if groq_key:
            os.environ["GROQ_API_KEY"] = groq_key

    with col_upload:
        uploaded_file = st.file_uploader(
            "Drop your resume here",
            type=["pdf", "docx"],
            label_visibility="collapsed",
        )

        if uploaded_file:
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:10px;margin:0.8rem 0 1.2rem;">
                <span style="font-size:1.6rem">📎</span>
                <div>
                    <div style="color:#dcd9d3;font-size:0.95rem;font-weight:500">{uploaded_file.name}</div>
                    <div style="color:#5a6080;font-size:0.8rem">{round(uploaded_file.size / 1024, 1)} KB</div>
                </div>
            </div>""", unsafe_allow_html=True)

            parse_btn = st.button("⚡  Parse Resume", use_container_width=True)

            if parse_btn:
                file_bytes = uploaded_file.read()
                with st.spinner("Extracting text and running AI pipeline..."):
                    try:
                        result = process_resume(
                            file_bytes,
                            uploaded_file.name,
                            preferred_model=preferred,
                        )
                        st.session_state["result"] = result
                        st.session_state["filename"] = uploaded_file.name
                    except Exception as e:
                        st.error(f"**Parsing failed:** {e}")
                        st.session_state.pop("result", None)

    # ── Results ───────────────────────────────────────────────────────────────
    if "result" in st.session_state:
        result = st.session_state["result"]
        parsed = result["parsed"]
        confidence = result["confidence"]
        model_used = result["model_used"]

        st.markdown('<hr class="subtle-divider">', unsafe_allow_html=True)

        # Top bar
        col_title, col_model = st.columns([4, 1])
        with col_title:
            st.markdown('<p class="section-header">Parsed Resume</p>', unsafe_allow_html=True)
        with col_model:
            st.markdown(f"""
            <div style="text-align:right;padding-top:0.5rem">
                <span class="model-badge">
                    {'🤖' if model_used == 'openai' else '🦙'} {model_used.upper()}
                </span>
            </div>""", unsafe_allow_html=True)

        # ── Two-column layout: parsed data | confidence + json
        left, right = st.columns([3, 2], gap="large")

        with left:
            # Contact
            st.markdown('<p class="card-title">Contact Information</p>', unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            with c1:
                render_info_card("Full Name", parsed.get("full_name") or "", "👤")
            with c2:
                render_info_card("Email", parsed.get("email") or "", "✉")
            with c3:
                render_info_card("Phone", parsed.get("phone") or "", "📱")

            # Skills
            st.markdown('<hr class="subtle-divider">', unsafe_allow_html=True)
            st.markdown('<p class="card-title">Skills</p>', unsafe_allow_html=True)
            st.markdown('<div class="card" style="padding-bottom:1.2rem">', unsafe_allow_html=True)
            render_skills(parsed.get("skills", []))
            st.markdown('</div>', unsafe_allow_html=True)

            # Experience
            st.markdown('<hr class="subtle-divider">', unsafe_allow_html=True)
            st.markdown('<p class="card-title">Work Experience</p>', unsafe_allow_html=True)
            render_timeline(
                parsed.get("experience", []),
                {"title": "title", "sub_keys": ["company", "location"], "body": "description"},
            )

            # Education
            st.markdown('<hr class="subtle-divider">', unsafe_allow_html=True)
            st.markdown('<p class="card-title">Education</p>', unsafe_allow_html=True)
            render_timeline(
                parsed.get("education", []),
                {"title": "degree", "sub_keys": ["institution", "field_of_study"], "body": "gpa"},
            )

        with right:
            # Confidence
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<p class="card-title">Extraction Confidence</p>', unsafe_allow_html=True)
            render_confidence(confidence)
            st.markdown('</div>', unsafe_allow_html=True)

            # JSON output
            st.markdown('<p class="card-title" style="margin-top:1.2rem">Raw JSON Output</p>',
                        unsafe_allow_html=True)
            json_str = json.dumps(parsed, indent=2, ensure_ascii=False)
            st.markdown(f'<div class="json-container">{json_str}</div>',
                        unsafe_allow_html=True)

            st.download_button(
                label="⬇  Download JSON",
                data=json_str,
                file_name=f"parsed_resume_{st.session_state.get('filename', 'output')}.json",
                mime="application/json",
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
