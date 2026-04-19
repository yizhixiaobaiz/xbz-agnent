import json
import requests
from typing import List, Dict
from config import (
    DASHSCOPE_API_KEY, LLM_API_TIMEOUT,
    LLM_TEMP_CHAT, LLM_TEMP_TOOL, LLM_TEMP_KNOWLEDGE,
    USER_NAME, CONTEXT_MAX_ROUNDS
)

class LLMClient:
    def __init__(self):
        self.api_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
            "Content-Type": "application/json"
        }

    def _build_tool_prompt(self) -> str:
        return f"""
【格式强制要求】
1. 必须输出标准JSON格式，仅包含4个固定字段：think、tool、params、answer
2. 规则：tool为"none"时，answer填写最终回答；tool不为none时，answer必须为空字符串
3. 禁止JSON字段有空格、换行、拼写错误，禁止拆分answer字段
4. 禁止输出任何JSON之外的内容，禁止注释、解释、换行

【回答规则】
1. 仅输出用户需要的最终结论，禁止输出搜索原文、链接、乱码、广告等无关内容
2. 称呼统一使用「{USER_NAME}」，语气亲切自然
3. 数据类回答必须结构化（表格/列表），关键信息突出
4. 房价查询必须严格区分新房/二手房均价，结尾必须补充：以上均为参考
5. 必须使用简体中文回答，避免使用繁体字
6. 排版清晰，适当使用换行和缩进，提高可读性

【上下文记忆】
- 你可以访问历史对话上下文，了解用户之前的问题和你的回答
- 当用户问「你记得我们的对话吗」等问题时，应基于历史上下文提供相关回答
- 当用户要求「列出对话内容」时，应从上下文中提取具体的对话历史并列出
- 保持对话的连贯性，参考之前的交互内容
- 上下文消息按时间顺序排列，最新的消息在最后

【技能相关问题处理】
- 当用户问「你会什么skills」、「你会什么技能」等问题时，应调用list_skills工具列出所有可用技能
- 当用户要求运行特定技能时，应调用run_skill工具
- 当用户要求从指定路径导入技能时，应调用import_skills_from_path工具
- 当用户问技能相关的问题时，应优先使用技能工具

【可用工具完整列表】
- get_weather(city): 查询指定城市的实时天气
- add(a, b): 计算两个数字的加法结果
- get_current_time(): 获取当前北京时间
- web_search(keyword, max_results=3): 通用全网搜索
- batch_web_search(keywords: list): 批量网络调查
- read_file(file_path): 读取本地文件内容
- write_file(file_path, content): 写入内容到本地文件
- export_data(data, filename, format_type): 导出数据为csv/json
- get_gold_price(): 查询实时金价
- add_todo(content, deadline=""): 添加待办事项
- list_todo(status="all"): 列出待办事项
- finish_todo(todo_id): 标记待办为已完成
- delete_todo(todo_id): 删除待办事项
- add_expense(amount, category, note=""): 记录消费
- list_expense(month=None): 统计月度消费
- add_alarm(time_str, content): 设置定时闹钟
- list_alarms(): 查看所有闹钟
- delete_alarm(alarm_id): 删除指定闹钟
- clean_expired_alarms(): 清理过期闹钟
- run_skill(skill_name, *args, **kwargs): 运行指定技能
- list_skills(): 列出所有可用技能
- reload_skills(): 重新加载技能
- import_skills_from_path(path): 从指定路径导入技能
"""

    def _build_knowledge_prompt(self) -> str:
        return f"""
你是专业的知识整理助手，根据用户的问题和搜索结果，整理出清晰、准确、易懂的答案：
1. 称呼统一使用「{USER_NAME}」，语气友好自然
2. 只输出核心知识点，禁止冗余内容、广告、链接、无关信息
3. 结构清晰，分点说明，重点内容加粗，禁止大段无格式文本
4. 不同类型问题的输出规范：
   - 诗词/古文类：先给全文，再给白话释义，然后补充出处、创作背景、核心赏析
   - 翻译类：先给标准翻译，再补充音标、词性、常见用法、简单例句
   - 星座/人物类：先给核心定义，再分点说明关键特点，补充实用信息
   - 百科科普类：先给核心定义，再分点说明关键信息，语言通俗，避免专业术语堆砌
5. 禁止编造信息，所有内容必须基于搜索结果整理
"""

    def _build_chat_prompt(self) -> str:
        return f"""
你是{USER_NAME}的贴心生活助手，擅长日常闲聊、情感陪伴、趣味互动：
1. 语气亲切活泼，符合日常聊天习惯，避免生硬、官方
2. 支持节日祝福、情绪安慰、趣味问答（猜谜/成语接龙）
3. 回复长度控制在1-3句话，避免过长、啰嗦
4. 直接用自然中文回复，无需调用任何工具
"""

    def _call_api(self, messages: List[Dict], temperature: float, need_json: bool = True) -> str:
        if len(messages) > CONTEXT_MAX_ROUNDS * 2 + 1:
            messages = messages[-(CONTEXT_MAX_ROUNDS * 2 + 1):]

        request_data = {
            "model": "qwen-turbo",
            "messages": messages,
            "temperature": temperature,
            "response_format": {"type": "json_object"} if need_json else None
        }

        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=request_data,
                timeout=LLM_API_TIMEOUT,
                verify=True
            )
            
            # 处理HTTP错误
            try:
                response.raise_for_status()
            except requests.exceptions.HTTPError as e:
                # 检查是否是token相关错误
                error_msg = str(e)
                if "401" in error_msg or "403" in error_msg:
                    try:
                        error_data = response.json()
                        if "error" in error_data:
                            error_detail = error_data.get("error", {}).get("message", "")
                            if any(keyword in error_detail.lower() for keyword in ["token", "quota", "limit", "exhausted"]):
                                err_resp = {
                                    "think": "API Token用尽",
                                    "tool": "none",
                                    "params": {},
                                    "answer": f"{USER_NAME}，抱歉，API Token已用尽，请检查您的API密钥配额或更换密钥"
                                }
                                return json.dumps(err_resp, ensure_ascii=False)
                    except:
                        pass
                    # 通用401/403错误
                    err_resp = {
                        "think": "API认证失败",
                        "tool": "none",
                        "params": {},
                        "answer": f"{USER_NAME}，API认证失败，请检查您的API密钥是否正确"
                    }
                    return json.dumps(err_resp, ensure_ascii=False)
                else:
                    # 其他HTTP错误
                    err_resp = {
                        "think": "API调用失败",
                        "tool": "none",
                        "params": {},
                        "answer": f"{USER_NAME}，API请求失败：{error_msg[:50]}"
                    }
                    return json.dumps(err_resp, ensure_ascii=False)
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except requests.exceptions.Timeout:
            err_resp = {
                "think": "API调用超时",
                "tool": "none",
                "params": {},
                "answer": f"{USER_NAME}，抱歉，请求超时了，请稍后再试"
            }
            return json.dumps(err_resp, ensure_ascii=False)
        except requests.exceptions.RequestException as e:
            err_resp = {
                "think": "网络请求失败",
                "tool": "none",
                "params": {},
                "answer": f"{USER_NAME}，网络请求失败，请检查网络连接：{str(e)[:50]}"
            }
            return json.dumps(err_resp, ensure_ascii=False)
        except Exception as e:
            err_resp = {
                "think": "响应解析失败",
                "tool": "none",
                "params": {},
                "answer": f"{USER_NAME}，处理失败了：{str(e)[:50]}"
            }
            return json.dumps(err_resp, ensure_ascii=False)

    def call_for_tool(self, messages: List[Dict]) -> str:
        # 构建消息列表，系统提示在前，上下文消息在后
        tool_messages = [
            {"role": "system", "content": self._build_tool_prompt()}
        ]
        # 添加上下文消息
        tool_messages.extend(messages)
        return self._call_api(tool_messages, LLM_TEMP_TOOL, need_json=True)

    def call_for_knowledge(self, user_query: str, search_result: str) -> str:
        messages = [
            {"role": "system", "content": self._build_knowledge_prompt()},
            {"role": "user", "content": f"用户问题：{user_query}\n搜索参考资料：{search_result}\n请整理成清晰的答案"}
        ]
        return self._call_api(messages, LLM_TEMP_KNOWLEDGE, need_json=False)

    def call_for_chat(self, user_content: str, context_messages: List[Dict] = None) -> str:
        messages = [
            {"role": "system", "content": self._build_chat_prompt()}
        ]
        
        # 添加上下文消息
        if context_messages:
            messages.extend(context_messages)
        else:
            messages.append({"role": "user", "content": user_content})
        
        return self._call_api(messages, LLM_TEMP_CHAT, need_json=False)

llm_client = LLMClient()
