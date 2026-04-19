import json
from typing import List, Dict
from config import (
    USER_NAME,
    KNOWLEDGE_KEYWORDS, LIFE_KEYWORDS, CHAT_KEYWORDS
)
from core.llm_client import llm_client
from core.context_manager import context_manager
from tools.common_utils import format_title, format_output, format_error, format_success

def is_knowledge_question(user_input: str) -> bool:
    user_input = user_input.strip().lower()
    return any(keyword.lower() in user_input for keyword in KNOWLEDGE_KEYWORDS)

def is_chat_question(user_input: str) -> bool:
    user_input = user_input.strip().lower()
    # 如果包含'skills'或'技能'，不识别为闲聊模式
    if 'skills' in user_input or '技能' in user_input:
        return False
    return any(keyword.lower() in user_input for keyword in CHAT_KEYWORDS)

def agent_run(user_query: str):
    if not user_query or not user_query.strip():
        print(f"😯 {USER_NAME}，你还没说要做什么呢～")
        return

    # 添加用户消息到上下文
    context_manager.add_message("user", user_query)

    if is_knowledge_question(user_query):
        from tools.knowledge_tool import knowledge_query
        final_answer = knowledge_query(user_query)
        print("\n" + final_answer + "\n")
        # 添加助手回复到上下文
        context_manager.add_message("assistant", final_answer)
        return

    if is_chat_question(user_query):
        # 获取最近的上下文用于闲聊
        recent_context = context_manager.get_recent_context(3)  # 最近3轮对话
        # 构建消息列表，只包含role和content
        context_messages = [{"role": msg["role"], "content": msg["content"]} for msg in recent_context]
        # 确保最后一条消息是用户的
        if context_messages and context_messages[-1]["role"] != "user":
            context_messages.append({"role": "user", "content": user_query})
        elif not context_messages:
            context_messages.append({"role": "user", "content": user_query})
        
        final_answer = llm_client.call_for_chat(user_query, context_messages)
        print("\n" + final_answer + "\n")
        # 添加助手回复到上下文
        context_manager.add_message("assistant", final_answer)
        return

    from tools import TOOLS_MAP
    from tools.log_utils import log_info
    # 获取最近的上下文用于工具调用
    recent_context = context_manager.get_recent_context(3)  # 最近3轮对话
    # 构建消息列表，只包含role和content
    memory = [{"role": msg["role"], "content": msg["content"]} for msg in recent_context]
    # 确保最后一条消息是用户的
    if memory and memory[-1]["role"] != "user":
        memory.append({"role": "user", "content": user_query.strip()})
    elif not memory:
        memory.append({"role": "user", "content": user_query.strip()})
    
    max_round = 3

    for round_idx in range(max_round):
        try:
            llm_response = llm_client.call_for_tool(memory)
            # 记录思考过程到日志
            log_info(f"第 {round_idx+1} 轮思考: {llm_response}")

            fixed_response = llm_response.replace("ans wer", "answer").replace("ans wer", "answer")
            resp_json = json.loads(fixed_response)
            think = resp_json.get("think", "")
            tool_name = resp_json.get("tool", "none").strip()
            tool_params = resp_json.get("params", {})
            direct_answer = resp_json.get("answer", "")

            if tool_name == "none":
                print("\n" + direct_answer + "\n")
                # 添加助手回复到上下文
                context_manager.add_message("assistant", direct_answer)
                return

            if tool_name in TOOLS_MAP:
                # 记录工具调用到日志
                log_info(f"调用工具: {tool_name} 参数: {tool_params}")
                tool_result = TOOLS_MAP[tool_name](**tool_params)
                # 记录工具返回结果到日志
                log_info(f"工具返回: {str(tool_result)[:300] + '...' if len(str(tool_result)) > 300 else str(tool_result)}")

                memory.append({"role": "assistant", "content": llm_response})
                memory.append({
                    "role": "user",
                    "content": f"根据以下工具返回的结果，生成清晰友好的最终回答，开头称呼「{USER_NAME}」，结尾加合适的表情：{tool_result}"
                })

                final_llm_resp = llm_client.call_for_tool(memory)
                try:
                    final_resp_json = json.loads(final_llm_resp)
                    final_answer = final_resp_json.get("answer", tool_result)
                except:
                    final_answer = tool_result

                print("\n" + final_answer + "\n")
                # 添加助手回复到上下文
                context_manager.add_message("assistant", final_answer)
                return
            else:
                error_msg = f"{USER_NAME}，暂无「{tool_name}」这个工具哦😯"
                print("\n" + error_msg + "\n")
                # 添加错误消息到上下文
                context_manager.add_message("assistant", error_msg)
                return
        except Exception as e:
            error_msg = f"{USER_NAME}，处理你的请求时出错了：{str(e)[:50]}"
            # 记录错误到日志
            log_info(f"第 {round_idx+1} 轮执行失败：{e}")
            print("\n" + error_msg + "\n")
            # 添加错误消息到上下文
            context_manager.add_message("assistant", error_msg)
            return
