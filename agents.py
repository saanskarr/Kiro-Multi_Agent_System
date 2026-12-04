import os

from google.genai.errors import ServerError
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI  # pyrefly: ignore[missing-import]
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url

from dotenv import load_dotenv
load_dotenv()

def gemini_model(name: str) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(model=name, timeout=45, max_retries=1)


default_model = "gemini-3.5-flash-lite"
backup_model = "gemini-3.1-flash-lite"
primary_model = os.getenv("GEMINI_MODEL", default_model).removeprefix("models/")
if primary_model == backup_model:
    backup_model = default_model

llm = gemini_model(primary_model).with_fallbacks(
    [gemini_model(backup_model)], exceptions_to_handle=(ServerError,)
)

#1st agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],

    )

def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )

# writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()

# 3rd agent - crtic chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic = critic_prompt | llm | StrOutputParser()
