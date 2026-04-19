import json
import hashlib
import csv
import re
from datetime import datetime, timedelta
from typing import Any, Optional
from config import (
    CACHE_ENABLE, CACHE_FILE, CACHE_EXPIRE_HOURS, CACHE_MAX_ITEMS,
    EXPORT_DIR, USER_NAME
)

def get_cache(cache_key: str) -> Optional[Any]:
    if not CACHE_ENABLE:
        return None
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            cache = json.load(f)
        if cache_key in cache["data"]:
            cache_time = datetime.strptime(cache["data"][cache_key]["time"], "%Y-%m-%d %H:%M:%S")
            if datetime.now() - cache_time < timedelta(hours=CACHE_EXPIRE_HOURS):
                return cache["data"][cache_key]["value"]
            else:
                del cache["data"][cache_key]
                cache["meta"]["count"] = len(cache["data"])
                with open(CACHE_FILE, "w", encoding="utf-8") as f:
                    json.dump(cache, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"读取缓存失败: {e}")
    return None

def set_cache(cache_key: str, value: Any):
    if not CACHE_ENABLE:
        return
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            cache = json.load(f)
    except:
        cache = {"data": {}, "meta": {"count": 0}}

    if cache["meta"]["count"] >= CACHE_MAX_ITEMS:
        oldest_key = min(cache["data"].keys(), key=lambda k: cache["data"][k]["time"])
        del cache["data"][oldest_key]
        cache["meta"]["count"] -= 1

    cache["data"][cache_key] = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "value": value
    }
    cache["meta"]["count"] = len(cache["data"])

    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def clean_search_text(text: str) -> str:
    # 过滤非中文字符和基本标点符号
    text = re.sub(r"[^\u4e00-\u9fff\d\.\,\，\。\：\:\s\/元㎡%￥\(\)（）\[\]【】]", "", text)
    
    # 分割并清理行
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    
    # 去重
    unique_lines = list(dict.fromkeys(lines))
    
    # 过滤短行
    min_line_length = 3 if any(len(line) > 10 for line in unique_lines) else 5
    filtered_lines = [line for line in unique_lines if len(line) >= min_line_length]
    
    # 过滤重复信息
    final_lines = []
    seen_content = set()
    for line in filtered_lines:
        # 提取核心内容（忽略数字和标点）
        core_content = re.sub(r"[\d\.\,\，\。\：\:\s\/元㎡%￥\(\)（）\[\]【】]", "", line)
        if len(core_content) > 5 and core_content not in seen_content:
            seen_content.add(core_content)
            final_lines.append(line)
        elif len(core_content) <= 5:
            # 短内容直接保留
            final_lines.append(line)
    
    return "\n".join(final_lines)

def extract_number(text: str) -> Optional[float]:
    matches = re.findall(r"\d{1,4}(?:,\d{3})*\.\d{2}|\d{1,4}\.\d{2}|\d{3,4}", text)
    for m in matches:
        return float(m.replace(",", ""))
    return None

def export_data(data: Any, filename: str, format_type: str = "csv") -> str:
    try:
        if not isinstance(data, (list, dict)):
            return f"{USER_NAME}，仅支持列表/字典格式数据导出"

        filename = re.sub(r'[\\/:*?"<>|]', "_", filename)
        filepath = EXPORT_DIR / f"{filename}.{format_type}"

        if format_type == "csv":
            if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                with open(filepath, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=data[0].keys())
                    writer.writeheader()
                    writer.writerows(data)
                return f"{USER_NAME}，数据已导出至：{filepath}"
            else:
                return f"{USER_NAME}，CSV导出仅支持非空列表字典格式"

        elif format_type == "json":
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return f"{USER_NAME}，数据已导出至：{filepath}"
        else:
            return f"{USER_NAME}，仅支持csv/json格式导出"
    except Exception as e:
        return f"{USER_NAME}，导出失败：{str(e)[:100]}"

# 统一输出格式工具函数
def format_title(title: str, level: int = 1) -> str:
    """格式化标题
    
    Args:
        title: 标题内容
        level: 标题级别 (1-3)
        
    Returns:
        格式化后的标题字符串
    """
    if level == 1:
        return f"\n=== {title} ===\n"
    elif level == 2:
        return f"\n--- {title} ---\n"
    else:
        return f"\n{title}\n"

def format_list(items: list, ordered: bool = False) -> str:
    """格式化列表
    
    Args:
        items: 列表项
        ordered: 是否为有序列表
        
    Returns:
        格式化后的列表字符串
    """
    if not items:
        return ""
    
    result = ""
    for i, item in enumerate(items, 1):
        if ordered:
            result += f"  {i}. {item}\n"
        else:
            result += f"  - {item}\n"
    return result

def format_code(code: str) -> str:
    """格式化代码块
    
    Args:
        code: 代码内容
        
    Returns:
        格式化后的代码块字符串
    """
    if not code:
        return ""
    
    lines = code.split("\n")
    indented_lines = [f"    {line}" for line in lines]
    return "\n" + "\n".join(indented_lines) + "\n"

def format_error(error_type: str, message: str) -> str:
    """格式化错误信息
    
    Args:
        error_type: 错误类型
        message: 错误信息
        
    Returns:
        格式化后的错误信息字符串
    """
    return f"\n[错误] [{error_type}] {message}\n"

def format_success(message: str) -> str:
    """格式化成功信息
    
    Args:
        message: 成功信息
        
    Returns:
        格式化后的成功信息字符串
    """
    return f"\n[成功] {message}\n"

def format_output(content: str, content_type: str = "text") -> str:
    """统一格式化输出
    
    Args:
        content: 内容
        content_type: 内容类型 (text, list, code, error, success)
        
    Returns:
        格式化后的输出字符串
    """
    if content_type == "list":
        if isinstance(content, list):
            return format_list(content)
        else:
            return content
    elif content_type == "code":
        return format_code(content)
    elif content_type == "error":
        if isinstance(content, dict) and "type" in content and "message" in content:
            return format_error(content["type"], content["message"])
        else:
            return format_error("错误", str(content))
    elif content_type == "success":
        return format_success(content)
    else:
        # 处理普通文本，确保适当的换行
        lines = content.split("\n")
        processed_lines = []
        for line in lines:
            if len(line) > 72:
                # 简单的换行处理
                words = line.split()
                current_line = ""
                for word in words:
                    if len(current_line) + len(word) + 1 <= 72:
                        current_line += f" {word}"
                    else:
                        processed_lines.append(current_line.strip())
                        current_line = word
                if current_line:
                    processed_lines.append(current_line)
            else:
                processed_lines.append(line)
        return "\n".join(processed_lines) + "\n"
