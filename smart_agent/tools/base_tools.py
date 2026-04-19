from datetime import datetime
import pytz
from pathlib import Path
from config import USER_NAME

def get_current_time() -> str:
    beijing_tz = pytz.timezone('Asia/Shanghai')
    now = datetime.now(beijing_tz)
    weekday_map = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    weekday = weekday_map[now.weekday()]
    return f"{USER_NAME}，当前时间是：{now.strftime('%Y年%m月%d日')} {weekday} {now.strftime('%H:%M:%S')}⏰"

def add(a: float, b: float) -> str:
    try:
        a = float(a)
        b = float(b)
        return f"{USER_NAME}，{a} + {b} = {a+b}哦～"
    except ValueError:
        return f"{USER_NAME}，请输入有效的数字哦"

def read_file(file_path: str) -> str:
    try:
        safe_path = Path(file_path).resolve()
        if not safe_path.exists():
            return f"{USER_NAME}，文件 {file_path} 不存在"
        with open(safe_path, "r", encoding="utf-8") as f:
            content = f.read()
        return f"文件 {file_path} 的内容：\n{content[:1000]}..." if len(content) > 1000 else f"文件 {file_path} 的内容：\n{content}"
    except PermissionError:
        return f"{USER_NAME}，没有权限读取文件 {file_path}"
    except Exception as e:
        return f"{USER_NAME}，读取文件失败：{str(e)[:50]}"

def write_file(file_path: str, content: str) -> str:
    try:
        safe_path = Path(file_path).resolve()
        safe_path.parent.mkdir(exist_ok=True)
        with open(safe_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"{USER_NAME}，文件 {file_path} 写入成功！"
    except PermissionError:
        return f"{USER_NAME}，没有权限写入文件 {file_path}"
    except Exception as e:
        return f"{USER_NAME}，写入文件失败：{str(e)[:50]}"
