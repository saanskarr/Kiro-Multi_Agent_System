# Kiro Research Desk

Kiro turns a research question into a report with source links and a separate critique. Ask a question in the Streamlit workspace, choose a focus, and follow the search agent, reader, writer and critic as each finishes its part.

[Open the live research desk](https://kiro-ag.streamlit.app/)

![Kiro workspace showing a grid-storage question and the four research stages](docs/images/workspace.png)

<details>
<summary>View the mobile workspace</summary>

<img src="docs/images/mobile.png" width="320" alt="Kiro’s question editor and research controls on a phone-sized screen">

</details>

## Follow a question through Kiro

For a question like “How do sodium-ion and lithium-ion batteries compare for grid storage?”, select **Compare perspectives** and start the run.

1. The search agent uses Tavily to retrieve up to five results per search, including URLs and snippets.
2. The reader picks a relevant URL and extracts up to 3,000 characters of source text.
3. The writer uses the search findings and reading notes to draft a report with key findings and source links.
4. The critic reads the draft and returns a score, strengths and suggested improvements. Its score is a model assessment.

Open **Notebook** to inspect the source material behind the report, refine the question, compare two completed runs or download a report as Markdown. Runs stay in the current Streamlit session.

## Run locally

Use Python 3.12. From the project directory, install the dependencies and start the app.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Put `GEMINI_API_KEY` and `TAVILY_API_KEY` in your local `.env` file. The terminal version runs with `python pipeline.py`.

## Deploy on Streamlit Community Cloud

1. Push the application files and `requirements.txt` to GitHub.
2. In Community Cloud, select **Create app**, select the repository and branch, and set the entry point to `app.py`.
3. In **Advanced settings**, select Python 3.12 and enter the following root-level secrets with your own values.

   ```toml
   GEMINI_API_KEY = "your-gemini-key"
   TAVILY_API_KEY = "your-tavily-key"
   ```

4. Deploy, verify the app’s sharing settings, and submit a topic to test the hosted pipeline. Runs use the Gemini and Tavily accounts associated with those keys.

[Streamlit Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
