"""
3-agent SEO content pipeline.

Agent 1 — Trend Research Agent: finds trending angles, subtopics, and pain points.
Agent 2 — Content Creator Agent: writes a full blog post.
Agent 3 — SEO Agent: produces SEO metadata package.

All agents call OpenAI gpt-4o-mini and return structured JSON.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from openai import OpenAI

MODEL = "gpt-4o-mini"


def _client() -> OpenAI:
    """Build an OpenAI client. Raises a clear error if the key is missing."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and fill it in."
        )
    return OpenAI(api_key=api_key)


def _chat_json(system: str, user: str) -> Dict[str, Any]:
    """Call gpt-4o-mini in JSON mode and return the parsed dict."""
    client = _client()
    resp = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        temperature=0.7,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    raw = resp.choices[0].message.content or "{}"
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"_raw": raw}


# ---------------------------------------------------------------------------
# Agent 1 — Trend Research Agent
# ---------------------------------------------------------------------------

TREND_SYSTEM = """You are a senior SEO trend researcher.
Given a topic, produce a JSON object with these exact keys:
{
  "topic": "<the input topic>",
  "trending_angles": [ {"angle": "...", "why_it_matters": "..."} , ...  (5 items) ],
  "subtopics": [ "...", ... (6 items) ],
  "audience_pain_points": [ {"pain_point": "...", "context": "..."}, ... (5 items) ],
  "search_intent": "informational | commercial | transactional | navigational",
  "target_audience": "<one sentence>",
  "content_hook": "<one compelling sentence the blog post should open with>"
}
Return ONLY the JSON object. No markdown, no commentary."""


def trend_research_agent(topic: str) -> Dict[str, Any]:
    """Agent 1: research trending angles, subtopics, and pain points."""
    user = f"Research the topic: {topic}\n\nProduce the JSON exactly as specified."
    return _chat_json(TREND_SYSTEM, user)


# ---------------------------------------------------------------------------
# Agent 2 — Content Creator Agent
# ---------------------------------------------------------------------------

CONTENT_SYSTEM = """You are an expert long-form content writer.
You will receive a JSON object with trending angles, subtopics, and pain points
for a given topic. Write a full blog post optimised for those trending angles.

Return a JSON object with these exact keys:
{
  "title": "<compelling H1 title>",
  "intro": "<150-200 word introduction that opens with the content_hook>",
  "sections": [
    {"heading": "...", "body": "<250-350 word section addressing a trending angle / pain point>"},
    {"heading": "...", "body": "..."},
    {"heading": "...", "body": "..."}
  ],
  "conclusion": "<120-180 word conclusion with a clear CTA>",
  "word_count_estimate": <integer>
}
The body should be plain prose (no markdown).
There must be exactly 3 sections.
Return ONLY the JSON object."""


def content_creator_agent(research: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 2: write a blog post based on Agent 1's research."""
    user = (
        "Here is the trend research JSON. Write the blog post:\n\n"
        + json.dumps(research, indent=2)
    )
    return _chat_json(CONTENT_SYSTEM, user)


# ---------------------------------------------------------------------------
# Agent 3 — SEO Agent
# ---------------------------------------------------------------------------

SEO_SYSTEM = """You are a technical SEO specialist.
You will receive a finished blog post as JSON. Produce a complete SEO package.

Return a JSON object with these exact keys:
{
  "keywords": {
    "primary": ["...", "...", "..."],
    "secondary": ["...", "...", "...", "...", "...", "...", "..."]
  },
  "meta_title": "<under 60 characters, includes primary keyword>",
  "meta_description": "<under 160 characters, compelling, includes primary keyword>",
  "open_graph": {
    "og:title": "...",
    "og:description": "...",
    "og:type": "article",
    "og:image_alt": "<descriptive alt text for the social image>"
  },
  "twitter_card": {
    "twitter:card": "summary_large_image",
    "twitter:title": "...",
    "twitter:description": "..."
  },
  "url_slug": "<lowercase-hyphenated-slug, max 60 chars, no stop words>"
}

Strict rules:
- keywords.primary MUST have exactly 3 items.
- keywords.secondary MUST have exactly 7 items.
- Total keywords = 10.
- meta_title MUST be <= 60 characters.
- meta_description MUST be <= 160 characters.
- url_slug MUST be lowercase, hyphen-separated, with no special characters.
Return ONLY the JSON object."""


def seo_agent(content: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 3: produce the SEO metadata package."""
    user = (
        "Here is the finished blog post JSON. Produce the SEO package:\n\n"
        + json.dumps(content, indent=2)
    )
    return _chat_json(SEO_SYSTEM, user)
