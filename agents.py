import os

from google.genai.errors import ServerError
from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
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

primary_llm = gemini_model(primary_model)
backup_llm = gemini_model(backup_model)
llm = primary_llm.with_fallbacks([backup_llm], exceptions_to_handle=(ServerError,))


class GeminiFallback(AgentMiddleware):
    def wrap_model_call(self, request, handler):
        try:
            return handler(request)
        except ServerError:
            return handler(request.override(model=backup_llm))

    async def awrap_model_call(self, request, handler):
        try:
            return await handler(request)
        except ServerError:
            return await handler(request.override(model=backup_llm))


def build_search_agent():
    return create_agent(
        model=primary_llm,
        tools=[web_search],
        middleware=[GeminiFallback()],
    )


def build_reader_agent():
    return create_agent(
        model=primary_llm,
        tools=[scrape_url],
        middleware=[GeminiFallback()],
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
