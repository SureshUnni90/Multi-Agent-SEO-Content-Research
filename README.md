# 3-Agent SEO Content Pipeline

A Streamlit app that chains three OpenAI `gpt-4o-mini` agents to turn a single
topic into a publish-ready SEO content package.

| Agent | Role | Output |
| --- | --- | --- |
| 1. Trend Research | Mines trending angles, subtopics, audience pain points | Structured research JSON |
| 2. Content Creator | Writes a full blog post (title, intro, 3 sections, conclusion) | Blog post JSON |
| 3. SEO Agent | Builds the SEO package (keywords, meta, OG, slug) | SEO package JSON |

## Quick start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure your API key
cp .env.example .env
# then edit .env and paste your OpenAI key

# 3. Run the app
streamlit run app.py
```

The app opens at <http://localhost:8501>. Enter a topic, click
**Run Pipeline**, and watch each agent run in turn. The final SEO package
appears in a copyable text box at the bottom of the page.

## Files

- `app.py` — Streamlit UI
- `agents.py` — The three agent functions
- `requirements.txt` — Python dependencies
- `.env.example` — Template for your API key (copy to `.env`)
