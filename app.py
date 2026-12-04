import base64
import os
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from time import monotonic

import streamlit as st
from dotenv import load_dotenv
from google.genai.errors import ServerError
from langgraph.errors import GraphRecursionError


ASSETS = Path(__file__).parent / "assets"
FOCUS = {
    "Overview": "",
    "Latest developments": "Prioritize the most recent verifiable developments. Include publication dates.",
    "Compare perspectives": "Compare at least two perspectives and identify where the evidence differs.",
}
STARTERS = {
    "NVIDIA chips": "What changed in NVIDIA’s latest chip announcements?",
    "Energy storage": "How do sodium-ion and lithium-ion batteries compare for grid storage?",
    "Space exploration": "What are the latest findings about water on the Moon?",
}
STAGES = (
    ("Search agent", "Find relevant sources"),
    ("Reader agent", "Extract evidence from the sources"),
    ("Writer", "Synthesize a sourced report"),
    ("Critic", "Evaluate the report and its gaps"),
)
VIEWS = ("Report", "Search findings", "Reading notes", "Critique")
FIELDS = dict(zip(VIEWS, ("report", "search_results", "scraped_content", "feedback")))


@st.cache_data
def hero_art():
    return base64.b64encode((ASSETS / "contours.webp").read_bytes()).decode()


def draft(question, focus="Overview"):
    st.session_state.question = question
    st.session_state.angle = focus
    st.session_state.page = "Workspace"


def activity(slot, active=None, *, finished=False, failed=False):
    rows = []
    for index, (name, description) in enumerate(STAGES):
        state = ""
        marker = str(index + 1)
        if finished or (active is not None and index < active):
            state, marker = "done", "✓"
        elif index == active:
            state = "failed" if failed else "active"
            marker = "!" if failed else marker
        label = {"active": "Running", "failed": "Stopped", "done": "Complete"}.get(state, "Waiting")
        current = ' aria-current="step"' if state == "active" else ""
        rows.append(
            f'<li class="{state}"{current}><span class="marker" aria-hidden="true">{marker}</span><div>'
            f'<strong>{name}</strong><small>{description}</small></div>'
            f'<span class="stage-state">{label}</span></li>'
        )
    slot.html('<section class="track" aria-label="Agent activity"><h3>Agent activity</h3>'
              '<ol aria-live="polite">' + "".join(rows) + '</ol></section>')


def run(question, angle, slot):
    if not question.strip():
        st.warning("Enter a research question or choose a starting point.")
        return
    if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")) or not os.getenv("TAVILY_API_KEY"):
        st.error("The app owner needs to configure the Gemini and Tavily API keys.")
        return

    stage = -1

    def update(_message):
        nonlocal stage
        stage += 1
        activity(slot, stage)

    started = monotonic()
    try:
        from pipeline import run_research_pipeline

        query = question.strip()
        if FOCUS[angle]:
            query += "\n\nResearch focus: " + FOCUS[angle]
        result = run_research_pipeline(query, on_stage=update)
    except ServerError:
        message = "Both Gemini models are unavailable. Your question is ready to retry."
    except GraphRecursionError:
        message = "The agent reached its step limit. Narrow the question and try again."
    except Exception:
        message = "Research stopped. Check the service credentials and quota, then retry."
    else:
        activity(slot, finished=True)
        st.session_state.runs.append(dict(
            topic=question.strip(), angle=angle, result=result,
            created=datetime.now(timezone.utc).strftime("%H:%M UTC"), seconds=round(monotonic() - started),
        ))
        st.session_state.selected = len(st.session_state.runs) - 1
        st.session_state.open_notebook = True
        st.rerun()
    activity(slot, stage if stage >= 0 else None, failed=True)
    st.error(message)


def workspace():
    left, right = st.columns([1.6, 1], gap="large")
    with left:
        st.subheader("Ask a research question")
        question = st.text_area("Research question", key="question", label_visibility="collapsed",
                                placeholder="What would you like to investigate?", height=110)
        st.caption("Try a starting point")
        with st.container(horizontal=True, key="starters"):
            for label, prompt in STARTERS.items():
                st.button(label, on_click=draft, args=(prompt,), icon=":material/north_west:")
        angle = st.selectbox("Research focus", list(FOCUS), key="angle")
        submitted = st.button("Start research", type="primary", icon=":material/arrow_forward:")
    with right:
        slot = st.empty()
        activity(slot)
    if submitted:
        run(question, angle, slot)


def notebook():
    runs = st.session_state.runs
    if not runs:
        st.subheader("Your research notebook")
        st.write("Completed reports appear here for the duration of this browser session.")
        st.button("Start a research question", on_click=draft, args=("",))
        return

    def run_label(index):
        entry = runs[index]
        return f"{index + 1}. {entry['topic']}"

    indices = list(reversed(range(len(runs))))
    selected = st.selectbox("Saved research", indices, key="selected", format_func=run_label)
    entry = runs[selected]
    st.subheader(entry["topic"])
    elapsed = f"  /  {entry['seconds']}s elapsed" if entry["seconds"] is not None else ""
    st.caption(f"{entry['angle']}  /  {entry['created']}{elapsed}")
    with st.container(horizontal=True):
        st.button("Refine question", icon=":material/edit:", on_click=draft, args=(entry["topic"], entry["angle"]))
        st.download_button("Download report", entry["result"]["report"], f"research-{selected + 1}.md",
                           mime="text/markdown", icon=":material/download:")
    other = None
    if len(runs) > 1 and st.toggle("Compare with another run"):
        other = st.selectbox("Compare against", [i for i in indices if i != selected], format_func=run_label)
    section = st.radio("Read section", VIEWS, horizontal=True, label_visibility="collapsed")
    field = FIELDS[section]
    if other is None:
        st.markdown(entry["result"][field])
    else:
        for column, item in zip(st.columns(2), (entry, runs[other])):
            with column:
                st.markdown("#### " + escape(item["topic"]))
                st.markdown(item["result"][field])


st.set_page_config(page_title="Kiro | Research desk", layout="wide")
load_dotenv()
st.html((ASSETS / "desk.css").read_text())
if "runs" not in st.session_state:
    st.session_state.runs = []
    if "completed" in st.session_state:
        topic, result = st.session_state.completed
        st.session_state.runs.append(dict(topic=topic, result=result, angle="Overview", created="Earlier this session", seconds=None))
st.session_state.setdefault("page", "Workspace")
if st.session_state.pop("open_notebook", False):
    st.session_state.page = "Notebook"

brand, navigation = st.columns([1, 2], vertical_alignment="center")
brand.html('<div class="brand"><i aria-hidden="true">K</i> Kiro</div>')
with navigation:
    page = st.segmented_control("Navigation", ["Workspace", "Notebook"], key="page",
                                required=True, label_visibility="collapsed",
                                format_func=lambda p: f"Notebook ({len(st.session_state.runs)})" if p == "Notebook" else p)
title, description = ("Research desk", "Follow a question from its first source to a reviewed report.")
if page == "Notebook":
    title, description = "Research notebook", "Revisit reports, inspect the evidence, and compare your runs."
st.html(f'<header class="mast" style="background-image:url(data:image/webp;base64,{hero_art()})">'
        f'<h1>{title}</h1><p>{description}</p></header>')
if page == "Workspace":
    workspace()
else:
    notebook()
