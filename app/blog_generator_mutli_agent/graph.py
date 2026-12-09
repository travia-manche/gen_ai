from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
from streamlit import feedback
from typing import Literal

from state import BlogState
from agent import GetLLM, research_agent, writer_agent, editor_agent


max_revision = 3
llm_obj = GetLLM()


def researcher_node(state: BlogState):
    """Researcher Agents generates (or revises) the research outline"""
    llm = llm_obj.get_llm()
    researcher_data = research_agent(llm, topic=state.topic, audience=state.audience, feedback=state.research_feedback)
    state.research = researcher_data
    state.research_feedback = ""
    return state


def human_review_researcher_node(state: BlogState):
    """Pause and ask the user to approve the research or send the feedback"""
    decision = interrupt({
                            "stage": "researcher_review",
                            "research": state.research,
                            "instructions": "Reply 'approved' to continue writing the blog, or describe what you want to change it and send back to researcher"
                        })
    if isinstance(decision, dict):
        action = decision.get("action", "approved")
        feedback = decision.get("feedback", "")
    else:
        text = str(decision)
        action = "approved" if text.lower() in ["approved", "approve", "yes", "y", "go ahead", "continue"] else ""
        feedback = "" if action == "approved" else text

    state.research_feedback = feedback
    return state


def writer_node(state: BlogState):
    """Write Agents generates (or revises) the blog draft for the topic selected"""
    llm = llm_obj.get_llm()
    draft_data = writer_agent(llm, topic=state.topic, audience=state.audience, feedback=state.draft_feedback)
    state.research = draft_data
    state.research_feedback = ""
    return state


def human_review_draft_node(state: BlogState):
    """Pause and ask the user to approve the draft or send the feedback"""
    decision = interrupt({
                            "stage": "draft_review",
                            "research": state.draft,
                            "instructions": "Reply 'approved' to sent to the editor, or describe what you want to change it and send back to writer"
                        })
    if isinstance(decision, dict):
        action = decision.get("action", "approved")
        feedback = decision.get("feedback", "")
    else:
        text = str(decision)
        action = "approved" if text.lower() in ["approved", "approve", "yes", "y", "go ahead", "continue"] else ""
        feedback = "" if action == "approved" else text

    state.draft_feedback = feedback
    return state


def editor_node(state: BlogState):
    """Editor node will polish the blog post for the topic selected."""
    llm = llm_obj.get_llm()
    final_data = editor_agent(llm, topic=state.topic, draft=state.draft)
    state.final_blog = final_data
    return state


"""Build Conditional Edges"""


def router_after_researcher_review(state: BlogState) -> Literal["researcher", "writer"]:
    if state.research_feedback:
        return "researcher"
    else:
        return "writer"


def router_after_draft_review(state: BlogState) -> Literal["writer", "editor"]:
    if state.draft_feedback and state.revision_count < max_revision:
        return "writer"
    else:
        return "editor"


"""Build the Graph"""


def build_blog_graph():
    builder = StateGraph(BlogState)

    # Add Nodes

    builder.add_node("researcher", researcher_node)
    builder.add_node("review_researcher", human_review_researcher_node)
    builder.add_node("writer", writer_node)
    builder.add_node("review_draft", human_review_draft_node)
    builder.add_node("editor", editor_node)

    # Add Edges

    builder.add_edge(START, "researcher")
    builder.add_edge("researcher", "review_researcher")
    builder.add_conditional_edges("review_researcher",
                                  router_after_researcher_review,
                                  {"researcher": "researcher", "writer": "writer"}
                                  )
    builder.add_edge("writer", "review_draft")
    builder.add_conditional_edges("review_draft",
                                  router_after_draft_review,
                                  {"writer": "writer", "editor": "editor"}
                                  )
    builder.add_edge("editor", END)

    graph = builder.compile(checkpointer=InMemorySaver())
    return graph

