from langchain.tools import tool
from tavily import TavilyClient
from dotenv import load_dotenv
from rich import print
import os

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query : str) -> str:
    """Search the web for recent and reliable information on a topic. Returs Titles, URLs and snippets"""
    results=tavily.search(query=query,max_results=5)
    out = []
    for r in results['results']:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )
    return "\n---\n".join(out)

@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    try:
        response = tavily.extract(urls=[url], format="text", timeout=15)
        for result in response["results"]:
            if result.get("raw_content"):
                return result["raw_content"][:3000]
        return "No readable content was available at this URL."
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"


if __name__ == "__main__":
    print(web_search.invoke("What is the recent news of war"))

