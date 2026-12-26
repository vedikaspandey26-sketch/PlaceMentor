"""LangGraph AI Mentor router supporting replan, add_company, start_interview, and explain_concept."""

import json
import logging
from typing import Any, Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from app.services.llm_service import GeminiUnavailableError, generate_structured

logger = logging.getLogger(__name__)

ChatAction = Literal["replan", "add_company", "start_interview", "explain_concept"]


class ChatAgentState(TypedDict, total=False):
    user_id: int
    message: str
    history: list[dict[str, str]]
    context: str
    action: ChatAction
    company_name: str
    company_role: str
    company_description: str
    interview_type: Literal["dsa", "system_design", "behavioral"]
    concept_topic: str
    resource_query: str
    reply: str
    suggested_actions: list[str]
    action_result: dict[str, Any]
    method: str


class RouteDecision(BaseModel):
    action: ChatAction
    company_name: str = ""
    company_role: str = "Software Engineer"
    company_description: str = ""
    interview_type: Literal["dsa", "system_design", "behavioral"] = "dsa"
    concept_topic: str = ""
    resource_query: str = ""


class MentorExplainOut(BaseModel):
    reply: str = Field(min_length=5)
    suggested_actions: list[str] = Field(default_factory=list, max_length=4)
    resource_query: str = ""


ROUTE_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "action": {"type": "STRING", "enum": ["replan", "add_company", "start_interview", "explain_concept"]},
        "company_name": {"type": "STRING"},
        "company_role": {"type": "STRING"},
        "company_description": {"type": "STRING"},
        "interview_type": {"type": "STRING", "enum": ["dsa", "system_design", "behavioral"]},
        "concept_topic": {"type": "STRING"},
        "resource_query": {"type": "STRING"},
    },
    "required": ["action", "company_name", "company_role", "company_description", "interview_type", "concept_topic", "resource_query"],
}

EXPLAIN_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "reply": {"type": "STRING"},
        "suggested_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
        "resource_query": {"type": "STRING"},
    },
    "required": ["reply", "suggested_actions", "resource_query"],
}


def _heuristic_route(message: str) -> RouteDecision:
    low = message.lower()
    if any(k in low for k in ("replan", "adjust my plan", "reschedule", "lighter plan", "adapt plan", "adapt my plan")):
        return RouteDecision(action="replan")
    if any(k in low for k in ("start interview", "mock interview", "practice interview", "quiz me in an interview")):
        itype: Literal["dsa", "system_design", "behavioral"] = "dsa"
        if "system design" in low or "design" in low:
            itype = "system_design"
        elif "behavior" in low or "star" in low or "hr" in low:
            itype = "behavioral"
        return RouteDecision(action="start_interview", interview_type=itype)
    if any(k in low for k in ("add company", "add jd", "add job description", "target company")):
        return RouteDecision(action="add_company", company_name="", company_description=message)
    return RouteDecision(
        action="explain_concept",
        concept_topic=message[:80],
        resource_query=f"{message[:60]} tutorial" if any(w in low for w in ("video", "tutorial", "youtube", "explain", "how")) else "",
    )


def route_intent_node(state: ChatAgentState) -> ChatAgentState:
    message = state.get("message", "")
    context = state.get("context", "")
    prompt = (
        "Classify the student's message into one PlaceMentor router action:\n"
        "- replan: student wants to adjust, lighten, or regenerate their 7-day plan.\n"
        "- add_company: student wants to add a specific company or job description to target.\n"
        "- start_interview: student wants to start a DSA, system_design, or behavioral mock interview.\n"
        "- explain_concept: student is asking a question, seeking advice, or asking to explain a concept.\n\n"
        f"CONTEXT:\n{context}\n\nMESSAGE:\n{message}"
    )
    method = "gemini"
    try:
        decision = generate_structured(
            prompt=prompt,
            response_schema=ROUTE_SCHEMA,
            response_model=RouteDecision,
            temperature=0.1,
        )
    except GeminiUnavailableError:
        method = "heuristic"
        decision = _heuristic_route(message)

    return {
        "action": decision.action,
        "company_name": decision.company_name.strip(),
        "company_role": decision.company_role.strip() or "Software Engineer",
        "company_description": decision.company_description.strip(),
        "interview_type": decision.interview_type,
        "concept_topic": decision.concept_topic.strip(),
        "resource_query": decision.resource_query.strip(),
        "method": method,
    }


def explain_concept_node(state: ChatAgentState) -> ChatAgentState:
    message = state.get("message", "")
    context = state.get("context", "")
    history = json.dumps((state.get("history") or [])[-8:], ensure_ascii=False)
    prompt = (
        "You are PlaceMentor, a sharp AI campus placement mentor.\n"
        "Answer the student's question clearly and concisely (2-5 sentences or crisp bullets), "
        "grounded in their profile, target companies, skill gaps, and 7-day plan.\n"
        "Set resource_query to a short YouTube search phrase if a video tutorial would help, else empty string.\n\n"
        f"STUDENT CONTEXT\n{context}\n\nRECENT HISTORY\n{history}\n\nMESSAGE\n{message}"
    )
    method = state.get("method") or "gemini"
    try:
        out = generate_structured(
            prompt=prompt,
            response_schema=EXPLAIN_SCHEMA,
            response_model=MentorExplainOut,
            temperature=0.35,
        )
        return {
            "reply": out.reply.strip(),
            "suggested_actions": out.suggested_actions,
            "resource_query": out.resource_query.strip() or state.get("resource_query", ""),
            "action_result": {"action": "explain_concept"},
            "method": method,
        }
    except GeminiUnavailableError:
        return {
            "reply": (
                "Here is a focused way to tackle that: break the topic into core invariants, "
                "walk through one concrete example aloud, and connect it to your weakest gap areas on the Dashboard."
            ),
            "suggested_actions": ["Open 7-day plan", "Start mock interview", "Generate weekly report"],
            "resource_query": state.get("resource_query", ""),
            "action_result": {"action": "explain_concept"},
            "method": "heuristic",
        }


def action_stub_node(state: ChatAgentState) -> ChatAgentState:
    """Marks non-explain routed actions for execution in the transactional DB service."""
    return {
        "action_result": {"action": state.get("action", "explain_concept")},
    }


def _route_edge(state: ChatAgentState) -> str:
    action = state.get("action", "explain_concept")
    return "explain_concept" if action == "explain_concept" else "action_stub"


def build_chat_graph():
    graph = StateGraph(ChatAgentState)
    graph.add_node("route_intent", route_intent_node)
    graph.add_node("explain_concept", explain_concept_node)
    graph.add_node("action_stub", action_stub_node)

    graph.add_edge(START, "route_intent")
    graph.add_conditional_edges(
        "route_intent",
        _route_edge,
        {
            "explain_concept": "explain_concept",
            "action_stub": "action_stub",
        },
    )
    graph.add_edge("explain_concept", END)
    graph.add_edge("action_stub", END)
    return graph.compile()


chat_graph = build_chat_graph()

