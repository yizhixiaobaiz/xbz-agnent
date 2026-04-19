import hashlib
from config import TAVILY_API_KEY, DEFAULT_SEARCH_MAX_RESULTS
from tools.common_utils import get_cache, set_cache, clean_search_text, format_title, format_list, format_output

def web_search(keyword: str, max_results: int = DEFAULT_SEARCH_MAX_RESULTS) -> str:
    cache_key = hashlib.md5(f"web_search_{keyword}_{max_results}".encode()).hexdigest()
    cached_data = get_cache(cache_key)
    if cached_data:
        return cached_data

    if not TAVILY_API_KEY:
        return "搜索失败：未配置Tavily API Key"

    try:
        from tavily import TavilyClient
        tavily_client = TavilyClient(api_key=TAVILY_API_KEY)
        search_response = tavily_client.search(
            query=keyword,
            search_depth="basic",
            max_results=max_results,
            include_answer=False
        )

        # 提取搜索结果并按相关性排序
        results = search_response.get("results", [])
        # 按relevance_score排序，降序
        sorted_results = sorted(results, key=lambda x: x.get("relevance_score", 0), reverse=True)
        
        # 构建结果列表
        result_items = []
        for i, res in enumerate(sorted_results, 1):
            content = res.get("content", "")
            if any('\u4e00' <= char <= '\u9fff' for char in content):
                title = res.get("title", "")
                url = res.get("url", "")
                # 构建单个结果
                result_item = f"{i}. {title}\n   {content[:150]}..." if len(content) > 150 else f"{i}. {title}\n   {content}"
                if url:
                    result_item += f"\n   来源: {url}"
                result_items.append(result_item)
        
        # 格式化结果
        if result_items:
            clean_content = format_list(result_items, ordered=False)
        else:
            clean_content = "未找到相关结果"
            
        set_cache(cache_key, clean_content)
        return clean_content
    except ImportError:
        return "搜索失败：未安装tavily库，请执行 pip install tavily-python"
    except Exception as e:
        return f"搜索失败：{str(e)[:50]}"

def batch_web_search(keywords: list) -> str:
    if not isinstance(keywords, list) or len(keywords) == 0:
        return "请提供有效的调查关键词列表"

    result = "批量调查结果如下：\n\n"
    for idx, keyword in enumerate(keywords, 1):
        result += format_title(f"调查{idx}：{keyword}", level=2)
        result += f"{web_search(keyword, max_results=4)}\n"

    from tools.common_utils import export_data
    from datetime import datetime
    export_data(
        data={"keywords": keywords, "results": result},
        filename=f"批量调查_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        format_type="json"
    )
    return result
