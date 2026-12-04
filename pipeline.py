from collections.abc import Callable

from google.genai.errors import ServerError
from langgraph.errors import GraphRecursionError

from agents import build_search_agent, build_reader_agent, writer_chain, critic


def run_research_pipeline(topic: str, *, on_stage: Callable[[str], None] = print) -> dict:
    state={}

    #search agent working
    print("\n "+"="*50)
    on_stage("Step 1 of 4 · Searching for sources")
    print("="*50)

    search_agent = build_search_agent()
    search_result=search_agent.invoke({
        "messages": [("user", f"Use web_search to find recent, reliable information about {topic}. "
                              "Summarize the findings and include each source URL.")]
    }, config={"recursion_limit": 12})

    state["search_results"] = search_result['messages'][-1].text

    print("\n search result",state['search_results'])

    #reader agent working
    print("\n"+"="*50)
    on_stage("Step 2 of 4 · Reading source material")

    print("="*50)


    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and call scrape_url to read it.\n\n"
            f"Search Results:\n{state['search_results']}"
        )]
    }, config={"recursion_limit": 12})

    state['scraped_content'] = reader_result['messages'][-1].text

    print("\nScraped Content\n",state['scraped_content'])

    # step 3 - Writer agent working

    print("\n"+"="*50)
    on_stage("Step 3 of 4 · Writing the report")
    print("="*50)

    research_combined = (
        f"SEARCH RESULTS :\n{state['search_results']}"
        f"\n\n DETAILED SCRAPED CONTENT :\n{state['scraped_content']}"

    )
    state["report"]=writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })
    print("\n Final Report",state["report"])

    # critic report

    print("\n"+"="*50)
    on_stage("Step 4 of 4 · Reviewing the report")
    print("="*50)

    state["feedback"] = critic.invoke({
        "report":state['report']
    })

    print("\n Critic Feedback : \n",state["feedback"])

    return state

if __name__ == "__main__":
    topic = input("\n Enter a research topic: ")
    try:
        run_research_pipeline(topic)
    except ServerError as exc:
        raise SystemExit(
            f"Both Gemini models returned server errors (first HTTP {exc.code}). Please try again shortly."
        ) from None
    except GraphRecursionError:
        raise SystemExit("The agent reached its tool-call limit. Try a narrower research topic.") from None
    

    

