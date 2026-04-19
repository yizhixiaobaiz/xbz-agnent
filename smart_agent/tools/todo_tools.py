import json
import threading
from datetime import datetime
from config import DATA_DIR, USER_NAME

TODO_FILE = DATA_DIR / "todo.json"
_file_lock = threading.Lock()

def _load_todo() -> list:
    with _file_lock:
        if TODO_FILE.exists():
            with open(TODO_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

def _save_todo(todo_list: list):
    with _file_lock:
        with open(TODO_FILE, "w", encoding="utf-8") as f:
            json.dump(todo_list, f, ensure_ascii=False, indent=2)

def add_todo(content: str, deadline: str = "") -> str:
    todo_list = _load_todo()
    new_todo = {
        "id": len(todo_list) + 1,
        "content": content,
        "deadline": deadline,
        "status": "未完成",
        "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    todo_list.append(new_todo)
    _save_todo(todo_list)
    return f"{USER_NAME}，待办已添加✅：{content}（截止时间：{deadline if deadline else '无'}）"

def list_todo(status: str = "all") -> str:
    todo_list = _load_todo()
    if status == "unfinished":
        todo_list = [t for t in todo_list if t["status"] == "未完成"]
    elif status == "finished":
        todo_list = [t for t in todo_list if t["status"] == "已完成"]

    if not todo_list:
        return f"{USER_NAME}，暂无待办事项哦～"

    result = f"{USER_NAME}，待办清单📝：\n"
    for t in todo_list:
        result += f"{t['id']}. {t['content']} | 状态：{t['status']} | 截止：{t['deadline'] if t['deadline'] else '无'}\n"
    return result

def finish_todo(todo_id: int) -> str:
    todo_list = _load_todo()
    todo_id = int(todo_id)
    for t in todo_list:
        if t["id"] == todo_id:
            t["status"] = "已完成"
            _save_todo(todo_list)
            return f"{USER_NAME}，待办{todo_id}已标记为完成✅：{t['content']}"
    return f"{USER_NAME}，未找到ID为{todo_id}的待办"

def delete_todo(todo_id: int) -> str:
    todo_list = _load_todo()
    todo_id = int(todo_id)
    todo_list.sort(key=lambda x: x["create_time"])
    new_todo_list = [t for t in todo_list if t["id"] != todo_id]
    for idx, todo in enumerate(new_todo_list, start=1):
        todo["id"] = idx
    _save_todo(new_todo_list)
    return f"{USER_NAME}，已删除ID为{todo_id}的待办事项🗑️"
