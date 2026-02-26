from typing import Dict, Any, Callable, Literal
from langgraph.graph import StateGraph, END
from loguru import logger

from app.graph.state import AgentState, ConversationState
from app.graph.nodes import (
    intent_recognition_node,
    memory_retrieval_node,
    sql_generation_node,
    sql_execution_node,
    response_generation_node,
    save_conversation_node,
    error_handler_node
)


def should_generate_sql(state: AgentState) -> Literal["generate_sql", "skip_sql"]:
    if state["intent"] == "sql_query":
        return "generate_sql"
    return "skip_sql"


def has_error(state: AgentState) -> Literal["handle_error", "continue"]:
    if state.get("error_message"):
        return "handle_error"
    return "continue"


def create_graph() -> StateGraph:
    graph = StateGraph(AgentState)
    
    graph.add_node("intent_recognition", intent_recognition_node)
    graph.add_node("memory_retrieval", memory_retrieval_node)
    graph.add_node("sql_generation", sql_generation_node)
    graph.add_node("sql_execution", sql_execution_node)
    graph.add_node("response_generation", response_generation_node)
    graph.add_node("save_conversation", save_conversation_node)
    graph.add_node("error_handler", error_handler_node)
    
    graph.set_entry_point("intent_recognition")
    
    graph.add_conditional_edges(
        "intent_recognition",
        should_generate_sql,
        {
            "generate_sql": "memory_retrieval",
            "skip_sql": "response_generation"
        }
    )
    
    graph.add_edge("memory_retrieval", "sql_generation")
    
    graph.add_conditional_edges(
        "sql_generation",
        has_error,
        {
            "continue": "sql_execution",
            "handle_error": "error_handler"
        }
    )
    
    graph.add_conditional_edges(
        "sql_execution",
        has_error,
        {
            "continue": "response_generation",
            "handle_error": "error_handler"
        }
    )
    
    graph.add_edge("response_generation", "save_conversation")
    graph.add_edge("error_handler", "save_conversation")
    graph.add_edge("save_conversation", END)
    
    logger.info("LangGraph created successfully")
    return graph


async def initialize_state(user_id: int, session_id: str, user_query: str, schema: str = "") -> AgentState:
    return {
        "user_id": user_id,
        "session_id": session_id,
        "user_query": user_query,
        "intent": None,
        "intent_confidence": None,
        "retrieved_memories": [],
        "conversation_history": [],
        "generated_sql": None,
        "sql_execution_result": None,
        "execution_time": None,
        "error_message": None,
        "response": None,
        "metadata": {
            "schema": schema
        },
        "current_state": ConversationState.INIT,
        "step_count": 0
    }
