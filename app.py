"""Streamlit UI for the 3-agent SEO content pipeline."""

from __future__ import annotations

import json
import os
from typing import Any, Dict

import streamlit as st
from dotenv import load_dotenv

from agents import content_creator_agent, seo_agent, trend_research_agent

load_dotenv()

st.set_page_config(
    page_title="SEO Content Pipeline",
    page_icon="📝",
    layout="wide",
)

st.title("📝 3-Agent SEO Content Pipeline")
st.caption(
    "Trend Research → Content Creation → SEO packaging. "
    "Powered by OpenAI `gpt-4o-mini`."
)

# ---------------------------------------------------------------------------
# API key sanity check
# ---------------------------------------------------------------------------
if not os.getenv("OPENAI_API_KEY"):
    st.warning(
        "⚠️ `OPENAI_API_KEY` is not set. Copy `.env.example` to `.env` and "
        "add your key before running the pipeline."
    )

# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------
topic = st.text_input(
    "Topic",
    placeholder="e.g. AI for small business marketing",
    help="Give the pipeline a single topic. The agents will do the rest.",
)

run = st.button("🚀 Run Pipeline", type="primary", disabled=not topic.strip())


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _format_blog_post(content: Dict[str, Any]) -> str:
    """Render the blog post as readable markdown."""
    lines = [f"# {content.get('title', 'Untitled')}", ""]
    lines.append(content.get("intro", ""))
    lines.append("")
    for section in content.get("sections", []) or []:
        lines.append(f"## {section.get('heading', '')}")
        lines.append("")
        lines.append(section.get("body", ""))
        lines.append("")
    lines.append("## Conclusion")
    lines.append("")
    lines.append(content.get("conclusion", ""))
    return "\n".join(lines).strip()


def _format_seo_package(seo: Dict[str, Any]) -> str:
    """Render the final SEO package as a copy-friendly text block."""
    kw = seo.get("keywords", {}) or {}
    primary = kw.get("primary", []) or []
    secondary = kw.get("secondary", []) or []

    og = seo.get("open_graph", {}) or {}
    tw = seo.get("twitter_card", {}) or {}

    lines = [
        "=== SEO PACKAGE ===",
        "",
        "TARGET KEYWORDS",
        "Primary:",
        *[f"  - {k}" for k in primary],
        "Secondary:",
        *[f"  - {k}" for k in secondary],
        "",
        f"META TITLE ({len(seo.get('meta_title','') or '')} chars)",
        seo.get("meta_title", ""),
        "",
        f"META DESCRIPTION ({len(seo.get('meta_description','') or '')} chars)",
        seo.get("meta_description", ""),
        "",
        "URL SLUG",
        seo.get("url_slug", ""),
        "",
        "OPEN GRAPH TAGS",
        *[f'  <meta property="{k}" content="{v}" />' for k, v in og.items()],
        "",
        "TWITTER CARD TAGS",
        *[f'  <meta name="{k}" content="{v}" />' for k, v in tw.items()],
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Pipeline execution
# ---------------------------------------------------------------------------
if run:
    # Persist results in session state so the UI doesn't reset between reruns.
    st.session_state.pop("research", None)
    st.session_state.pop("content", None)
    st.session_state.pop("seo", None)

    status = st.status("Starting pipeline…", expanded=True)

    try:
        # --- Agent 1 ---
        status.update(label="🔎 Agent 1: Trend Research running…", state="running")
        st.write("Agent 1 — analysing the topic for trending angles and pain points.")
        research = trend_research_agent(topic.strip())
        st.session_state["research"] = research
        st.write("✅ Agent 1 finished.")

        # --- Agent 2 ---
        status.update(label="✍️ Agent 2: Content Creator running…", state="running")
        st.write("Agent 2 — writing the blog post.")
        content = content_creator_agent(research)
        st.session_state["content"] = content
        st.write("✅ Agent 2 finished.")

        # --- Agent 3 ---
        status.update(label="🏷️ Agent 3: SEO Agent running…", state="running")
        st.write("Agent 3 — generating the SEO package.")
        seo = seo_agent(content)
        st.session_state["seo"] = seo
        st.write("✅ Agent 3 finished.")

        status.update(label="🎉 Pipeline complete", state="complete", expanded=False)
    except Exception as exc:  # noqa: BLE001 — surface any error to the UI
        status.update(label=f"❌ Pipeline failed: {exc}", state="error")
        st.exception(exc)


# ---------------------------------------------------------------------------
# Output sections
# ---------------------------------------------------------------------------
research = st.session_state.get("research")
content = st.session_state.get("content")
seo = st.session_state.get("seo")

if research or content or seo:
    st.divider()
    st.subheader("Agent outputs")

    with st.expander("🔎 Agent 1 — Trend Research", expanded=False):
        if research:
            st.json(research)
        else:
            st.info("No output yet.")

    with st.expander("✍️ Agent 2 — Content Creator", expanded=False):
        if content:
            st.markdown(_format_blog_post(content))
            st.caption(
                f"Estimated word count: {content.get('word_count_estimate', 'n/a')}"
            )
            with st.popover("View raw JSON"):
                st.json(content)
        else:
            st.info("No output yet.")

    with st.expander("🏷️ Agent 3 — SEO Package", expanded=True):
        if seo:
            st.json(seo)
        else:
            st.info("No output yet.")

if seo:
    st.divider()
    st.subheader("📋 Final SEO Package (copyable)")
    st.text_area(
        "Copy everything below into your CMS / brief:",
        value=_format_seo_package(seo),
        height=420,
    )
    st.download_button(
        "Download SEO package as .txt",
        data=_format_seo_package(seo),
        file_name="seo_package.txt",
        mime="text/plain",
    )
    st.download_button(
        "Download full pipeline as JSON",
        data=json.dumps(
            {"research": research, "content": content, "seo": seo},
            indent=2,
        ),
        file_name="pipeline_output.json",
        mime="application/json",
    )
