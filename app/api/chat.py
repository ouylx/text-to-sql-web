from fastapi import APIRouter, Depends, HTTPException, status, Request

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from loguru import logger
import uuid

from app.graph import create_graph, initialize_state
from app.core.security import verify_token
from app.core.database import get_db_context
from app.core.redis_client import cache_get, cache_set
from app.services.sql_service import get_schema_info, format_schema_for_prompt

router = APIRouter()


class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    use_memory: bool = True


class ChatResponse(BaseModel):
    response: str
    sql: Optional[str] = None
    result: Optional[Any] = None
    execution_time: Optional[float] = None
    intent: Optional[str] = None
    session_id: str


class SQLExecuteRequest(BaseModel):
    sql: str


class SQLExecuteResponse(BaseModel):
    success: bool
    result: Optional[Any] = None
    execution_time: Optional[float] = None
    error: Optional[str] = None


async def get_user_from_token(request: Request) -> Dict[str, Any]:
    auth_header = request.headers.get("Authorization")
    
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    token = auth_header.split(" ")[1]
    payload = verify_token(token)
    user_id = payload.get("sub")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    return {"user_id": int(user_id)}


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, http_request: Request):
    try:
        user_info = await get_user_from_token(http_request)
        user_id = user_info["user_id"]
        
        session_id = request.session_id or str(uuid.uuid4())
        
        cache_key = f"schema:info"
        schema_info = await cache_get(cache_key)
        
        if not schema_info:
            schema_info = await get_schema_info()
            await cache_set(cache_key, schema_info, 86400)
        
        schema_text = format_schema_for_prompt(schema_info)
        
        state = await initialize_state(
            user_id=user_id,
            session_id=session_id,
            user_query=request.query,
            schema=schema_text
        )
        
        graph = create_graph()
        
        final_state = await graph.ainvoke(state)
        
        response_data = {
            "response": final_state.get("response", "抱歉，无法处理您的请求"),
            "sql": final_state.get("generated_sql"),
            "result": final_state.get("sql_execution_result"),
            "execution_time": final_state.get("execution_time"),
            "intent": final_state.get("intent"),
            "session_id": session_id
        }
        
        logger.info(f"Chat processed for user {user_id}, session {session_id}")
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat request"
        )


@router.post("/sql/execute", response_model=SQLExecuteResponse)
async def execute_sql(request: SQLExecuteRequest, http_request: Request):
    try:
        user_info = await get_user_from_token(http_request)
        
        from app.services.sql_service import execute_sql_safe
        
        result, execution_time, error = await execute_sql_safe(request.sql)
        
        if error:
            return SQLExecuteResponse(
                success=False,
                error=error
            )
        
        return SQLExecuteResponse(
            success=True,
            result=result,
            execution_time=execution_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"SQL execution error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to execute SQL"
        )


@router.get("/schema")
async def get_schema(http_request: Request):
    try:
        await get_user_from_token(http_request)
        
        cache_key = f"schema:info"
        schema_info = await cache_get(cache_key)
        
        if not schema_info:
            schema_info = await get_schema_info()
            await cache_set(cache_key, schema_info, 86400)
        
        return schema_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get schema error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get schema"
        )


@router.get("/history/{session_id}")
async def get_conversation_history(session_id: str, http_request: Request):
    try:
        user_info = await get_user_from_token(http_request)
        
        from app.services.memory_service import get_memory_manager
        memory_manager = get_memory_manager()
        
        history = await memory_manager.get_conversation_history(session_id, limit=20)
        
        return {
            "session_id": session_id,
            "history": history
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get history error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get conversation history"
        )


@router.delete("/history/{session_id}")
async def clear_conversation_history(session_id: str, http_request: Request):
    try:
        user_info = await get_user_from_token(http_request)
        
        from app.services.memory_service import get_memory_manager
        memory_manager = get_memory_manager()
        
        success = await memory_manager.clear_session_memory(session_id)
        
        if success:
            return {"message": "Conversation history cleared successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to clear conversation history"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Clear history error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear conversation history"
        )


@router.get("/sql/history")
async def get_sql_history(http_request: Request, limit: int = 20):
    try:
        user_info = await get_user_from_token(http_request)
        user_id = user_info["user_id"]
        
        from app.core.database import get_db_context
        from app.models import SQLHistory
        
        async with get_db_context() as db:
            histories = db.query(SQLHistory).filter(
                SQLHistory.user_id == user_id
            ).order_by(SQLHistory.created_at.desc()).limit(limit).all()
            
            result = []
            for hist in histories:
                result.append({
                    "id": hist.id,
                    "session_id": hist.session_id,
                    "natural_query": hist.natural_query,
                    "generated_sql": hist.generated_sql,
                    "execution_result": hist.execution_result,
                    "execution_time": hist.execution_time,
                    "is_correct": hist.is_correct,
                    "error_message": hist.error_message,
                    "created_at": hist.created_at.isoformat()
                })
            
            return {"histories": result}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get SQL history error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get SQL history"
        )


@router.post("/sql/{sql_id}/annotate")
async def annotate_sql(sql_id: int, annotation: Dict[str, Any], http_request: Request):
    try:
        user_info = await get_user_from_token(http_request)
        user_id = user_info["user_id"]
        
        from app.core.database import get_db_context
        from app.models import Annotation, SQLHistory
        
        async with get_db_context() as db:
            sql_history = db.query(SQLHistory).filter(
                SQLHistory.id == sql_id,
                SQLHistory.user_id == user_id
            ).first()
            
            if not sql_history:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="SQL history not found"
                )
            
            new_annotation = Annotation(
                user_id=user_id,
                sql_history_id=sql_id,
                is_correct=annotation.get("is_correct", False),
                feedback=annotation.get("feedback"),
                corrected_sql=annotation.get("corrected_sql")
            )
            
            db.add(new_annotation)
            
            sql_history.is_correct = annotation.get("is_correct")
            
            logger.info(f"SQL {sql_id} annotated by user {user_id}")
            
            return {"message": "Annotation saved successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Annotate SQL error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save annotation"
        )
