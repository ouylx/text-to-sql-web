from typing import Dict, Any, Optional
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from loguru import logger

from config import settings


class QwenService:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = settings.qwen.device
        self._load_model()
    
    def _load_model(self):
        try:
            logger.info(f"Loading Qwen model from {settings.qwen.model_path}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(
                settings.qwen.model_path,
                trust_remote_code=True
            )
            
            self.model = AutoModelForCausalLM.from_pretrained(
                settings.qwen.model_path,
                device_map="auto",
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                trust_remote_code=True
            )
            
            self.model.eval()
            logger.info("Qwen model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Qwen model: {str(e)}")
            raise
    
    def _generate(self, prompt: str, max_length: Optional[int] = None) -> str:
        try:
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                padding=True,
                truncation=True
            ).to(self.device)
            
            max_length = max_length or settings.qwen.max_length
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=max_length,
                    temperature=settings.qwen.temperature,
                    top_p=settings.qwen.top_p,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return response[len(prompt):].strip()
        except Exception as e:
            logger.error(f"Generation error: {str(e)}")
            raise
    
    async def generate_sql(self, context: Dict[str, Any]) -> str:
        query = context["query"]
        schema = context.get("schema", "")
        memories = context.get("memories", [])
        history = context.get("history", [])
        
        memories_text = ""
        if memories:
            memories_text = "\n".join([f"- {mem['text']}" for mem in memories[:3]])
        
        history_text = ""
        if history:
            history_text = "\n".join([f"{h['role']}: {h['content']}" for h in history[-5:]])
        
        prompt = f"""你是一个专业的SQL生成助手。根据用户的自然语言查询，生成准确的SQL语句。

数据库Schema:
{schema}

历史对话:
{history_text}

相关记忆:
{memories_text}

用户查询: {query}

请只输出SQL语句，不要包含任何解释或额外文字。SQL语句应该:
1. 符合MySQL语法
2. 使用正确的表名和字段名
3. 包含必要的WHERE条件
4. 使用适当的聚合函数
5. 正确处理NULL值

SQL:"""

        try:
            sql = self._generate(prompt, max_length=512)
            
            sql = sql.strip()
            if sql.startswith("```sql"):
                sql = sql[6:]
            if sql.startswith("```"):
                sql = sql[3:]
            if sql.endswith("```"):
                sql = sql[:-3]
            
            sql = sql.strip()
            
            logger.info(f"Generated SQL: {sql}")
            return sql
        except Exception as e:
            logger.error(f"Failed to generate SQL: {str(e)}")
            raise
    
    async def generate_response(self, context: Dict[str, Any]) -> str:
        query = context["query"]
        sql = context.get("sql", "")
        result = context.get("result")
        execution_time = context.get("execution_time")
        error = context.get("error")
        
        if error:
            prompt = f"""用户查询: {query}

生成的SQL: {sql}

执行错误: {error}

请用友好的语言向用户解释错误原因，并提供可能的解决方案。"""
        else:
            result_text = str(result) if result else "无结果"
            time_text = f"执行时间: {execution_time:.2f}秒" if execution_time else ""
            
            prompt = f"""用户查询: {query}

生成的SQL: {sql}

查询结果:
{result_text}

{time_text}

请用友好的语言向用户解释查询结果，并提供相关的数据洞察。如果结果为空，请解释可能的原因。"""
        
        try:
            response = self._generate(prompt, max_length=1024)
            logger.info(f"Generated response: {response[:100]}...")
            return response
        except Exception as e:
            logger.error(f"Failed to generate response: {str(e)}")
            return "抱歉，生成回复时出现错误。"
    
    async def chat(self, message: str, history: Optional[list] = None) -> str:
        prompt = f"""你是一个友好的数据查询助手。帮助用户查询和分析数据。

历史对话:
{self._format_history(history) if history else ''}

用户: {message}

助手:"""

        try:
            response = self._generate(prompt)
            return response
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return "抱歉，处理您的消息时出现错误。"
    
    def _format_history(self, history: list) -> str:
        if not history:
            return ""
        return "\n".join([f"{h.get('role', 'user')}: {h.get('content', '')}" for h in history])


_qwen_service: Optional[QwenService] = None


def get_qwen_service() -> QwenService:
    global _qwen_service
    if _qwen_service is None:
        _qwen_service = QwenService()
    return _qwen_service
