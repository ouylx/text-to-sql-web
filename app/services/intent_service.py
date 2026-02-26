from typing import Dict, Optional, List
from enum import Enum
import re
from loguru import logger


class IntentType(Enum):
    SQL_QUERY = "sql_query"
    DATA_EXPLORATION = "data_exploration"
    CLARIFICATION = "clarification"
    GREETING = "greeting"
    FAREWELL = "farewell"
    HELP = "help"
    OTHER = "other"


class IntentRecognizer:
    def __init__(self):
        self.patterns = {
            IntentType.SQL_QUERY: [
                r"(查询|找|显示|列出|统计|计算|汇总|平均|总计|最大|最小).*",
                r"select|count|sum|avg|max|min|group by|order by",
                r"有多少|多少个|哪些.*",
                r"按照.*分组|排序.*",
            ],
            IntentType.DATA_EXPLORATION: [
                r"(看看|查看|了解|分析|研究|探索).*数据",
                r"数据.*怎么样|情况如何",
                r"有什么.*数据",
            ],
            IntentType.CLARIFICATION: [
                r"(什么|怎么|如何|为什么|哪个).*",
                r"解释|说明|详细.*",
                r"什么意思|是什么",
            ],
            IntentType.GREETING: [
                r"^(你好|嗨|hello|hi|早上好|下午好|晚上好)",
                r"^(在吗|在线吗)",
            ],
            IntentType.FAREWELL: [
                r"^(再见|拜拜|bye|goodbye|谢谢|感谢)",
            ],
            IntentType.HELP: [
                r"(帮助|help|使用|怎么用|如何使用)",
                r"(功能|能做什么|支持什么)",
            ]
        }
    
    def recognize(self, text: str) -> Dict[str, any]:
        text_lower = text.lower().strip()
        
        scores = {}
        
        for intent_type, patterns in self.patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    score += 1
            scores[intent_type] = score
        
        max_score = max(scores.values())
        
        if max_score == 0:
            detected_intent = IntentType.OTHER
        else:
            detected_intent = max(scores, key=scores.get)
        
        confidence = min(max_score / 2.0, 1.0)
        
        result = {
            "intent": detected_intent.value,
            "confidence": confidence,
            "all_scores": {k.value: v for k, v in scores.items()}
        }
        
        logger.debug(f"Recognized intent: {result}")
        return result
    
    def is_sql_query(self, text: str) -> bool:
        result = self.recognize(text)
        return result["intent"] == IntentType.SQL_QUERY.value
    
    def needs_memory(self, text: str) -> bool:
        result = self.recognize(text)
        
        memory_needed_intents = [
            IntentType.SQL_QUERY.value,
            IntentType.CLARIFICATION.value
        ]
        
        return result["intent"] in memory_needed_intents
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        entities = {
            "tables": [],
            "columns": [],
            "conditions": [],
            "aggregations": []
        }
        
        aggregation_keywords = ["count", "sum", "avg", "max", "min", "总计", "平均", "最大", "最小", "数量"]
        for keyword in aggregation_keywords:
            if keyword in text.lower():
                entities["aggregations"].append(keyword)
        
        condition_keywords = ["where", "等于", "大于", "小于", "包含", "不等于", "where"]
        for keyword in condition_keywords:
            if keyword in text.lower():
                entities["conditions"].append(keyword)
        
        return entities


_intent_recognizer: Optional[IntentRecognizer] = None


def get_intent_recognizer() -> IntentRecognizer:
    global _intent_recognizer
    if _intent_recognizer is None:
        _intent_recognizer = IntentRecognizer()
    return _intent_recognizer
