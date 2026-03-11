import json
import re
import time
from typing import TypedDict, List, Dict, Any

from langsmith import traceable
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.core.config import settings
from app.prompts import SYSTEM_PROMPT
from app.services.yelp_client import YelpClient


class AgentState(TypedDict, total=False):
    user_message: str
    intent: str
    term: str
    location: str
    businesses: List[Dict[str, Any]]
    answer: str
    grounding_score: float


memory = MemorySaver()

llm = ChatOpenAI(
    model=settings.OPENAI_MODEL,
    api_key=settings.OPENAI_API_KEY,
    temperature=0.2,
)

yelp_client = YelpClient(settings.YELP_API_KEY)


def grounding_score(answer: str, businesses):
    if not businesses:
        return 0

    names = [b["name"].lower() for b in businesses if "name" in b]

    hits = 0
    for name in names:
        if name in answer.lower():
            hits += 1

    return round(hits / max(len(names), 1), 2)


def extract_location_and_term(text):

    patterns = [
        r"(?P<term>.+?)\s+in\s+(?P<location>.+)$",
        r"(?P<term>.+?)\s+near\s+(?P<location>.+)$",
    ]

    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return {
                "term": m.group("term"),
                "location": m.group("location"),
            }

    return {"term": text, "location": None}


# -------------------------------
# CLASSIFY NODE
# -------------------------------

@traceable(name="classify_node")
async def classify_node(state: AgentState):

    start = time.time()

    user_message = state["user_message"]

    prompt = f"""
Classify the intent.

Return JSON:
{{"intent":"yelp_search"}}

User:
{user_message}
"""

    result = await llm.ainvoke([
        SystemMessage(content="You classify intent."),
        HumanMessage(content=prompt),
    ])

    latency = round((time.time() - start) * 1000, 2)

    try:
        parsed = json.loads(result.content)
        intent = parsed.get("intent", "general_chat")
    except:
        intent = "general_chat"

    return {
        **state,
        "intent": intent,
    }


def route_after_classify(state):

    if state.get("intent") == "yelp_search":
        return "search_yelp"

    return "general_response"


# -------------------------------
# YELP SEARCH NODE
# -------------------------------

@traceable(name="search_yelp_node")
async def search_yelp_node(state: AgentState):

    user_message = state["user_message"]

    parsed = extract_location_and_term(user_message)

    term = parsed["term"]
    location = parsed["location"]

    if not location:
        return {
            **state,
            "answer": f"I need a location to search for {term}. Example: pizza in Chicago",
        }

    businesses = await yelp_client.search_businesses(
        term=term,
        location=location,
        limit=5,
    )

    return {
        **state,
        "term": term,
        "location": location,
        "businesses": businesses,
    }


# -------------------------------
# GENERAL CHAT
# -------------------------------

@traceable(name="general_response_node")
async def general_response_node(state: AgentState):

    user_message = state["user_message"]

    result = await llm.ainvoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_message),
    ])

    return {
        **state,
        "answer": result.content,
    }


# -------------------------------
# SUMMARIZE NODE
# -------------------------------

@traceable(name="summarize_results_node")
async def summarize_results_node(state: AgentState):

    businesses = state.get("businesses", [])
    term = state.get("term")
    location = state.get("location")

    if not businesses:
        return {
            **state,
            "answer": f"No results found for {term} in {location}",
        }

    business_json = json.dumps(businesses, indent=2)

    prompt = f"""
User asked for {term} in {location}

Results:
{business_json}

Recommend the best options.
"""

    result = await llm.ainvoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ])

    answer = result.content

    score = grounding_score(answer, businesses)

    return {
        **state,
        "answer": answer,
        "grounding_score": score,
    }


# -------------------------------
# GRAPH BUILD
# -------------------------------

def build_graph():

    graph = StateGraph(AgentState)

    graph.add_node("classify", classify_node)
    graph.add_node("search_yelp", search_yelp_node)
    graph.add_node("general_response", general_response_node)
    graph.add_node("summarize", summarize_results_node)

    graph.set_entry_point("classify")

    graph.add_conditional_edges(
        "classify",
        route_after_classify,
        {
            "search_yelp": "search_yelp",
            "general_response": "general_response",
        },
    )

    graph.add_edge("search_yelp", "summarize")

    graph.add_edge("summarize", END)

    graph.add_edge("general_response", END)

    return graph.compile(checkpointer=memory)


chat_graph = build_graph()


# -------------------------------
# RUN CHAT
# -------------------------------

@traceable(name="run_chat")
async def run_chat(user_message: str, thread_id: str):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    result = await chat_graph.ainvoke(
        {"user_message": user_message},
        config=config
    )

    return {
        "answer": result.get("answer", ""),
        "grounding_score": result.get("grounding_score", 0),
    }