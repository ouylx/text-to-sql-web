from typing import Dict, Any, List
from loguru import logger

from app.graph.state import AgentState, ConversationState
from app.services.intent_service import get_intent_recognizer
from app.services.memory_service import get_memory_manager


async def intent_recognition_node(state: AgentState) -> AgentState:
    logger.info(f"Executing intent recognition for query: {state['user_query']}")
    
    intent_recognizer = get_intent_recognizer()
    result = intent_recognizer.recognize(state["user_query"])
    
    state["intent"] = result["intent"]
    state["intent_confidence"] = result["confidence"]
    state["current_state"] = ConversationState.INTENT_RECOGNITION
    state["step_count"] += 1
    
    logger.info(f"Detected intent: {state['intent']} with confidence: {state['intent_confidence']}")
    return state


async def memory_retrieval_node(state: AgentState) -> AgentState:
    logger.info("Executing memory retrieval")
    
    memory_manager = get_memory_manager()
    
    should_load = memory_manager.should_load_memory(state["user_query"])
    
    if should_load:
        state["retrieved_memories"] = memory_manager.retrieve_memories(
            state["user_query"],
            k=5,
            threshold=0.7
        )
        
        state["conversation_history"] = await memory_manager.get_conversation_history(
            state["session_id"],
            limit=10
        )
        
        logger.info(f"Retrieved {len(state['retrieved_memories'])} memories")
    else:
        state["retrieved_memories"] = []
        state["conversation_history"] = []
        logger.info("Memory retrieval not needed for this query")
    
    state["current_state"] = ConversationState.MEMORY_RETRIEVAL
    state["step_count"] += 1
    return state


async def sql_generation_node(state: AgentState) -> AgentState:
    logger.info("Executing SQL generation")
    
    from app.services.qwen_service import get_qwen_service
    
    qwen_service = get_qwen_service()
    
    context = {
        "query": state["user_query"],
        "memories": state["retrieved_memories"],
        "history": state["conversation_history"],
        "schema": state["metadata"].get("schema", "")
    }
    
    generated_sql = await qwen_service.generate_sql(context)
    
    state["generated_sql"] = generated_sql
    state["current_state"] = ConversationState.SQL_GENERATION
    state["step_count"] += 1
    
    logger.info(f"Generated SQL: {state['generated_sql']}")
    return state


async def sql_execution_node(state: AgentState) -> AgentState:
    logger.info("Executing SQL")
    
    from app.services.sql_service import execute_sql_safe
    
    result, execution_time, error = await execute_sql_safe(state["generated_sql"])
    
    if error:
        state["error_message"] = error
        state["current_state"] = ConversationState.ERROR
    else:
        state["sql_execution_result"] = result
        state["execution_time"] = execution_time
        state["current_state"] = ConversationState.SQL_EXECUTION
    
    state["step_count"] += 1
    return state


async def response_generation_node(state: AgentState) -> AgentState:
    logger.info("Generating response")
    
    from app.services.qwen_service import get_qwen_service
    
    qwen_service = get_qwen_service()
    
    context = {
        "query": state["user_query"],
        "sql": state["generated_sql"],
        "result": state["sql_execution_result"],
        "execution_time": state["execution_time"],
        "error": state["error_message"]
    }
    
    response = await qwen_service.generate_response(context)
    
    state["response"] = response
    state["current_state"] = ConversationState.RESPONSE_GENERATION
    state["step_count"] += 1
    
    logger.info(f"Generated response: {state['response'][:100]}...")
    return state


async def save_conversation_node(state: AgentState) -> AgentState:
    logger.info("Saving conversation to database")
    
    from app.core.database import get_db_context
    from app.models import Conversation
    import uuid
    
    async with get_db_context() as db:
        message_id = str(uuid.uuid4())
        
        user_message = Conversation(
            user_id=state["user_id"],
            session_id=state["session_id"],
            message_id=message_id,
            role="user",
            content=state["user_query"],
            intent=state["intent"],
            metadata={
                "step_count": state["step_count"],
                "retrieved_memories_count": len(state["retrieved_memories"])
            }
        )
        db.add(user_message)
        
        if state["response"]:
            response_id = str(uuid.uuid4())
            assistant_message = Conversation(
                user_id=state["user_id"],
                session_id=state["session_id"],
                message_id=response_id,
                role="assistant",
                content=state["response"],
                intent=state["intent"],
                metadata={
                    "generated_sql": state["generated_sql"],
                    "execution_time": state["execution_time"]
                }
            )
            db.add(assistant_message)
        
        if state["generated_sql"]:
            from app.models import SQLHistory
            sql_history = SQLHistory(
                user_id=state["user_id"],
                session_id=state["session_id"],
                natural_query=state["user_query"],
                generated_sql=state["generated_sql"],
                execution_result=str(state["sql_execution_result"]) if state["sql_execution_result"] else None,
                execution_time=state["execution_time"],
                error_message=state["error_message"]
            )
            db.add(sql_history)
    
    state["current_state"] = ConversationState.COMPLETED
    state["step_count"] += 1
    
    logger.info("Conversation saved successfully")
    return state


async def error_handler_node(state: AgentState) -> AgentState:
    logger.error(f"Error occurred: {state['error_message']}")
    
    state["response"] = f"抱歉，处理您的请求时出现错误：{state['error_message']}"
    state["current_state"] = ConversationState.COMPLETED
    
    return state
