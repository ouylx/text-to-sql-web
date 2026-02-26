from typing import TypedDict, List, Dict, Any, Optional
from enum import Enum


class ConversationState(Enum):
    INIT = "init"
    INTENT_RECOGNITION = "intent_recognition"
    MEMORY_RETRIEVAL = "memory_retrieval"
    SQL_GENERATION = "sql_generation"
    SQL_EXECUTION = "sql_execution"
    RESPONSE_GENERATION = "response_generation"
    COMPLETED = "completed"
    ERROR = "error"


class AgentState(TypedDict):
    user_id: int
    session_id: str
    user_query: str
    intent: Optional[str]
    intent_confidence: Optional[float]
    retrieved_memories: List[Dict[str, Any]]
    conversation_history: List[Dict[str, Any]]
    generated_sql: Optional[str]
    sql_execution_result: Optional[Any]
    execution_time: Optional[float]
    error_message: Optional[str]
    response: Optional[str]
    metadata: Dict[str, Any]
    current_state: ConversationState
    step_count: int
