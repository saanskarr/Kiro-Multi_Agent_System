import os

import streamlit as st
from dotenv import load_dotenv
from google.genai.errors import ServerError
from langgraph.errors import GraphRecursionError


st.set_page_config(page_title="Research desk", layout="centered")
load_dotenv()

st.title("Research desk")
st.write("Research a question, inspect its sources, and review the critic’s feedback.")

with st.form("research"):
    topic = st.text_area(
        "Research topic",
        placeholder="What has NVIDIA announced about its next generation of chips?",
        height=100,
    ).strip()
    submitted = st.form_submit_button("Run research", type="primary")

if submitted:
    if not topic:
        st.warning("Enter a topic to start your research.")
    elif not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")) or not os.getenv("TAVILY_API_KEY"):
        st.error("Configure a Gemini API key and TAVILY_API_KEY in the app secrets to run research.")
    else:
        with st.status("Starting research…", expanded=True) as status:
            try:
                from pipeline import run_research_pipeline

                result = run_research_pipeline(topic, on_stage=status.write)
            except ServerError:
                status.update(label="Both Gemini models are unavailable. Try again shortly.", state="error")
            except GraphRecursionError:
                status.update(label="The agent reached its step limit. Try a narrower topic.", state="error")
            except Exception:
                status.update(label="Research stopped. Check the service credentials and quota, then retry.", state="error")
            else:
                st.session_state["completed"] = (topic, result)
                status.update(label="Research complete", state="complete", expanded=False)

if "completed" in st.session_state:
    saved_topic, result = st.session_state["completed"]
    st.divider()
    st.subheader(saved_topic)
    report, evidence, review = st.tabs(["Report", "Sources & notes", "Critique"])
    with report:
        st.markdown(result["report"])
        st.download_button("Download report", result["report"], "research-report.md", mime="text/markdown")
    with evidence:
        st.subheader("Search findings")
        st.markdown(result["search_results"])
        st.subheader("Reading notes")
        st.markdown(result["scraped_content"])
    with review:
        st.markdown(result["feedback"])
