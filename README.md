# Research desk

The Streamlit interface runs the search, reader, writer, and critic in `pipeline.py`.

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
