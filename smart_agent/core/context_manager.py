import json
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from config import DATA_DIR, CONTEXT_MAX_ROUNDS

CONTEXT_FILE = DATA_DIR / "conversation_context.json"
_file_lock = threading.Lock()

class ContextManager:
    """对话上下文管理器"""
    
    @staticmethod
    def _load_context() -> List[Dict]:
        """加载对话上下文"""
        with _file_lock:
            try:
                if CONTEXT_FILE.exists():
                    with open(CONTEXT_FILE, 'r', encoding='utf-8') as f:
                        return json.load(f)
            except Exception as e:
                print(f"加载上下文失败: {e}")
            return []
    
    @staticmethod
    def _save_context(context: List[Dict]):
        """保存对话上下文"""
        with _file_lock:
            try:
                # 限制上下文长度
                if len(context) > CONTEXT_MAX_ROUNDS * 2:
                    context = context[-(CONTEXT_MAX_ROUNDS * 2):]
                
                with open(CONTEXT_FILE, 'w', encoding='utf-8') as f:
                    json.dump(context, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"保存上下文失败: {e}")
    
    @staticmethod
    def get_context() -> List[Dict]:
        """获取当前对话上下文"""
        return ContextManager._load_context()
    
    @staticmethod
    def add_message(role: str, content: str):
        """添加对话消息"""
        context = ContextManager._load_context()
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        context.append(message)
        ContextManager._save_context(context)
    
    @staticmethod
    def clear_context():
        """清空对话上下文"""
        with _file_lock:
            try:
                if CONTEXT_FILE.exists():
                    CONTEXT_FILE.unlink()
            except Exception as e:
                print(f"清空上下文失败: {e}")
    
    @staticmethod
    def get_recent_context(max_rounds: int = None) -> List[Dict]:
        """获取最近的对话上下文"""
        context = ContextManager._load_context()
        if max_rounds:
            # 每轮包含用户和助手的消息，所以乘以2
            max_messages = max_rounds * 2
            if len(context) > max_messages:
                context = context[-max_messages:]
        return context

context_manager = ContextManager()