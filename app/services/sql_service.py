from typing import Any, List, Dict, Tuple, Optional
import re
import time
from sqlalchemy import text
from loguru import logger

from app.core.database import get_db_context


def validate_sql(sql: str) -> Tuple[bool, Optional[str]]:
    dangerous_keywords = [
        r'\b(DROP|DELETE|TRUNCATE|ALTER|INSERT|UPDATE|CREATE)\b',
        r'\b(SCRIPT|JAVASCRIPT|VBSCRIPT|ONLOAD|ONERROR)\b',
        r'\b(EXEC|EXECUTE|XP_|SP_)\b',
        r'\b(SHUTDOWN|GRANT|REVOKE)\b',
        r'(--|;|/\*|\*/)',
        r'\b(UNION\s+(ALL\s+)?SELECT)\b',
        r'\b(OR\s+1\s*=\s*1|AND\s+1\s*=\s*1)\b'
    ]
    
    for pattern in dangerous_keywords:
        if re.search(pattern, sql, re.IGNORECASE):
            return False, f"检测到危险SQL操作: {pattern}"
    
    if not re.match(r'^\s*(SELECT|WITH)\s', sql, re.IGNORECASE):
        return False, "只允许SELECT查询语句"
    
    return True, None


async def execute_sql_safe(sql: str) -> Tuple[Any, Optional[float], Optional[str]]:
    is_valid, error = validate_sql(sql)
    
    if not is_valid:
        return None, None, error
    
    try:
        start_time = time.time()
        
        async with get_db_context() as db:
            result = db.execute(text(sql))
            rows = result.fetchall()
            
            columns = list(result.keys())
            data = [dict(zip(columns, row)) for row in rows]
            
            execution_time = time.time() - start_time
            
            logger.info(f"SQL executed successfully in {execution_time:.2f}s, returned {len(data)} rows")
            return data, execution_time, None
    
    except Exception as e:
        error_msg = f"SQL执行错误: {str(e)}"
        logger.error(error_msg)
        return None, None, error_msg


async def get_schema_info() -> Dict[str, Any]:
    try:
        async with get_db_context() as db:
            tables_query = text("""
                SELECT TABLE_NAME, TABLE_COMMENT
                FROM information_schema.TABLES
                WHERE TABLE_SCHEMA = DATABASE()
                ORDER BY TABLE_NAME
            """)
            
            tables_result = db.execute(tables_query)
            tables = tables_result.fetchall()
            
            schema = {}
            
            for table in tables:
                table_name = table[0]
                table_comment = table[1] or ""
                
                columns_query = text("""
                    SELECT COLUMN_NAME, DATA_TYPE, COLUMN_COMMENT, IS_NULLABLE
                    FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = DATABASE()
                    AND TABLE_NAME = :table_name
                    ORDER BY ORDINAL_POSITION
                """)
                
                columns_result = db.execute(columns_query, {"table_name": table_name})
                columns = columns_result.fetchall()
                
                schema[table_name] = {
                    "comment": table_comment,
                    "columns": [
                        {
                            "name": col[0],
                            "type": col[1],
                            "comment": col[2] or "",
                            "nullable": col[3] == "YES"
                        }
                        for col in columns
                    ]
                }
            
            logger.info(f"Retrieved schema info for {len(schema)} tables")
            return schema
    
    except Exception as e:
        logger.error(f"Failed to get schema info: {str(e)}")
        return {}


def format_schema_for_prompt(schema: Dict[str, Any]) -> str:
    if not schema:
        return "无法获取数据库schema信息"
    
    schema_text = []
    
    for table_name, table_info in schema.items():
        schema_text.append(f"表名: {table_name}")
        if table_info.get("comment"):
            schema_text.append(f"  说明: {table_info['comment']}")
        
        schema_text.append("  字段:")
        for col in table_info.get("columns", []):
            col_desc = f"    - {col['name']} ({col['type']})"
            if col.get("comment"):
                col_desc += f": {col['comment']}"
            schema_text.append(col_desc)
        
        schema_text.append("")
    
    return "\n".join(schema_text)


async def execute_analytics_sql(sql: str) -> Dict[str, Any]:
    try:
        start_time = time.time()
        
        async with get_db_context() as db:
            result = db.execute(text(sql))
            rows = result.fetchall()
            
            columns = list(result.keys())
            data = [dict(zip(columns, row)) for row in rows]
            
            execution_time = time.time() - start_time
            
            analytics = {
                "row_count": len(data),
                "column_count": len(columns),
                "columns": columns,
                "data": data,
                "execution_time": execution_time
            }
            
            if data:
                numeric_columns = [col for col in columns if isinstance(data[0].get(col), (int, float))]
                
                if numeric_columns:
                    analytics["statistics"] = {}
                    for col in numeric_columns:
                        values = [row[col] for row in data if row[col] is not None]
                        if values:
                            analytics["statistics"][col] = {
                                "min": min(values),
                                "max": max(values),
                                "avg": sum(values) / len(values)
                            }
            
            return analytics
    
    except Exception as e:
        logger.error(f"Analytics SQL execution error: {str(e)}")
        return {
            "error": str(e),
            "row_count": 0,
            "column_count": 0
        }
