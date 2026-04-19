import hashlib
from config import USER_NAME
from tools.search_tools import web_search
from tools.common_utils import get_cache, set_cache
from core.llm_client import llm_client

def knowledge_query(user_query: str) -> str:
    cache_key = hashlib.md5(f"knowledge_{user_query}".encode()).hexdigest()
    cached_result = get_cache(cache_key)
    if cached_result:
        return f"{cached_result}\n（注：以上为缓存数据，最新信息请重新搜索）"

    search_result = web_search(user_query, max_results=5)
    if "搜索失败" in search_result:
        return f"{USER_NAME}，抱歉，知识查询失败了：{search_result}"

    final_answer = llm_client.call_for_knowledge(user_query, search_result)
    set_cache(cache_key, final_answer)

    return final_answer
