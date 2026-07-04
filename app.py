import streamlit as st
from openai import OpenAI
import json
import os

# ---------- CONFIG ----------
st.set_page_config(page_title="AI Resume Matcher", page_icon="🎯", layout="wide")

# The API key is read from an environment variable (set this before running,
# or use Streamlit secrets when you deploy — see README for both).
# This uses Groq's free API (no credit card required) via its OpenAI-compatible endpoint.
API_KEY = os.environ.get("GROQ_API_KEY", "")

client = OpenAI(api_key=API_KEY, base_url="https://api.groq.com/openai/v1") if API_KEY else None

# ---------- CORE LOGIC ----------
def analyze_match(resume_text: str, jd_text: str) -> dict:
    """Send resume + JD to Claude and get back a structured match analysis."""

    prompt = f"""You are an expert technical recruiter. Compare the RESUME against the JOB DESCRIPTION below.

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}

Return ONLY a valid JSON object (no markdown fences, no extra text) with this exact structure:
{{
  "match_score": <integer 0-100>,
  "summary": "<one sentence overall assessment>",
  "missing_keywords": ["<skill/keyword 1>", "<skill/keyword 2>", ...],
  "matching_strengths": ["<strength 1>", "<strength 2>", ...],
  "suggestions": ["<specific actionable suggestion 1>", "<suggestion 2>", "<suggestion 3>"]
}}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )

    raw_text = response.choices[0].message.content.strip()

    # Safety net: strip accidental markdown fences if the model adds them
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]

    return json.loads(raw_text)


# ---------- UI ----------
st.title("🎯 AI Resume ↔ Job Description Matcher")
st.caption("Paste your resume and a job description to see how well they align — and how to improve the fit.")

if not API_KEY:
    st.warning("⚠️ No API key found. Set the GROQ_API_KEY environment variable before running this app. See README.md for instructions.")

col1, col2 = st.columns(2)

with col1:
    resume_text = st.text_area("📄 Your Resume", height=350, placeholder="Paste your resume text here...")

with col2:
    jd_text = st.text_area("💼 Job Description", height=350, placeholder="Paste the job description here...")

analyze_clicked = st.button("🔍 Analyze Match", type="primary", use_container_width=True)

if analyze_clicked:
    if not API_KEY:
        st.error("Please set your GROQ_API_KEY first.")
    elif not resume_text.strip() or not jd_text.strip():
        st.error("Please paste both a resume and a job description.")
    else:
        with st.spinner("Analyzing match..."):
            try:
                result = analyze_match(resume_text, jd_text)

                st.divider()

                # Score display
                score = result.get("match_score", 0)
                score_col, summary_col = st.columns([1, 3])
                with score_col:
                    st.metric("Match Score", f"{score}/100")
                    st.progress(score / 100)
                with summary_col:
                    st.info(result.get("summary", ""))

                st.divider()

                res_col1, res_col2 = st.columns(2)

                with res_col1:
                    st.subheader("✅ Matching Strengths")
                    for item in result.get("matching_strengths", []):
                        st.markdown(f"- {item}")

                    st.subheader("⚠️ Missing Keywords / Skills")
                    for item in result.get("missing_keywords", []):
                        st.markdown(f"- {item}")

                with res_col2:
                    st.subheader("💡 Suggestions to Improve Your Resume")
                    for i, item in enumerate(result.get("suggestions", []), 1):
                        st.markdown(f"**{i}.** {item}")

            except json.JSONDecodeError:
                st.error("Couldn't parse the AI's response. Try again — this can happen occasionally.")
            except Exception as e:
                st.error(f"Something went wrong: {e}")

st.divider()
st.caption("Built with Streamlit + Groq API (Llama 3.3 70B) — free, no credit card required")
