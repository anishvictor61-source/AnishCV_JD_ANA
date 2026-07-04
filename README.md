# AI Resume ↔ Job Description Matcher

A simple AI tool that compares a resume against a job description and returns:
- A match score (0-100)
- Missing keywords/skills
- Matching strengths
- Specific suggestions to improve the resume for that job

Built with **Streamlit** (UI) + **Groq API** (analysis, running Llama 3.3 70B) — **100% free, no credit card required**.

---

## 1. Prerequisites

- Python 3.9+
- A free Groq API key → go to https://console.groq.com, sign up with email or Google, then go to "API Keys" and create a new key. No credit card, no payment info needed. Free tier gives you 30 requests/minute and 14,400 requests/day — far more than you'll need for a demo.

## 2. Setup (run this locally)

```bash
# 1. Go into the project folder
cd resume-matcher

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your API key as an environment variable
export GROQ_API_KEY="your-key-here"       # on Windows (cmd): set GROQ_API_KEY=your-key-here
                                            # on Windows (PowerShell): $env:GROQ_API_KEY="your-key-here"

# 5. Run the app
streamlit run app.py
```

Your browser will open automatically at `http://localhost:8501`. Paste a resume and a JD, hit "Analyze Match", and you're done.

## 3. Deploying it live (so you have a shareable link/demo for interviews)

**Easiest option: Streamlit Community Cloud (free)**

1. Push this folder to a public GitHub repo.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click "New app", select your repo and `app.py` as the entry point.
4. Under "Advanced settings" → "Secrets", add:
   ```
   GROQ_API_KEY = "your-key-here"
   ```
5. Deploy. You'll get a public URL like `yourapp.streamlit.app`.

(Note: if you deploy this way, you'd want to switch the API key line in `app.py` from `os.environ.get(...)` to `st.secrets["GROQ_API_KEY"]` — Streamlit Cloud injects secrets that way. Happy to update the code for you if you go this route.)

## 4. How it works (for your interview explanation)

1. User pastes resume text + job description text into two text areas.
2. On button click, both texts are inserted into a prompt sent to Llama 3.3 70B (via Groq's API), asking it to act as a recruiter and return a **structured JSON response** (score, strengths, gaps, suggestions).
3. The JSON is parsed and rendered back into the UI as a score bar + organized lists.
4. Error handling covers: missing API key, empty inputs, malformed JSON from the model, and general API failures.
5. Groq's API is OpenAI-compatible, so the code uses the standard `openai` Python SDK pointed at Groq's endpoint (`base_url="https://api.groq.com/openai/v1"`) instead of Groq's own SDK — this is a common pattern worth mentioning in an interview, since it shows you understand API compatibility layers.

## 5. Ideas to extend it (good talking points for "what would you improve")

- Accept PDF/DOCX uploads instead of pasted text (use `pypdf` or `python-docx`)
- Let the tool **rewrite** specific resume bullet points, not just suggest changes
- Add a history/database (SQLite) to track multiple JD comparisons over time
- Support batch mode: one resume against multiple JDs, ranked by fit
- Add authentication if you want multiple users
- Swap in a different free model (Groq also offers Llama 4 Scout, Qwen3, Gemma 2, Mixtral) to compare quality/speed

## 6. Tech stack summary

| Layer | Tool |
|---|---|
| UI | Streamlit |
| AI / reasoning | Groq API (Llama 3.3 70B) — free tier |
| Language | Python |
| Deployment | Streamlit Community Cloud |

## 7. Why Groq instead of a paid API?

Groq's free tier requires no credit card and no payment method at all — you just sign up and generate a key. It's rate-limited (30 requests/minute, 14,400/day) rather than a paid-credits system, and those limits are generous enough for personal projects, prototypes, and interview demos. The tradeoff is that Groq only hosts open-source models (like Llama and Qwen) rather than proprietary ones like GPT or Claude — but for a project like this, the quality difference won't matter.
