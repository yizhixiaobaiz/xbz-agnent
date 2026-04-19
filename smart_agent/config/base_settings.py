import os
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"
LOG_DIR = BASE_DIR / "logs"

DATA_DIR.mkdir(exist_ok=True)
EXPORT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", " ")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", " ")
WEATHER_KEY = os.getenv("WEATHER_KEY", "")

USER_NAME = "主人"
CONTEXT_MAX_ROUNDS = 5
ALARM_CHECK_INTERVAL = 10
DEFAULT_SEARCH_MAX_RESULTS = 3
LLM_API_TIMEOUT = 30

LLM_TEMP_CHAT = 0.7
LLM_TEMP_TOOL = 0.05
LLM_TEMP_KNOWLEDGE = 0.3

CACHE_ENABLE = True
CACHE_FILE = DATA_DIR / "cache.json"
CACHE_EXPIRE_HOURS = 2
CACHE_MAX_ITEMS = 200

def validate_config() -> Optional[str]:
    errors = []
    if not DASHSCOPE_API_KEY or len(DASHSCOPE_API_KEY) < 10:
        errors.append("通义千问API Key配置无效，请替换为你的有效密钥")
    if not TAVILY_API_KEY or len(TAVILY_API_KEY) < 20:
        errors.append("Tavily API Key配置无效，请替换为你的有效密钥")
    if CACHE_EXPIRE_HOURS < 0:
        errors.append("缓存过期时间不能为负数")
    return "; ".join(errors) if errors else None
