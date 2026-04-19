from .base_tools import get_current_time, add, read_file, write_file
from .search_tools import web_search, batch_web_search
from .knowledge_tool import knowledge_query
from .life_tools import get_weather, get_gold_price
from .todo_tools import add_todo, list_todo, finish_todo, delete_todo
from .account_tools import add_expense, list_expense
from .alarm_tools import add_alarm, list_alarms, delete_alarm, clean_expired_alarms, start_alarm_thread
from .common_utils import export_data
from .skill_tools import run_skill, list_skills, reload_skills, import_skills_from_path

TOOLS_MAP = {
    "get_weather": get_weather,
    "add": add,
    "get_current_time": get_current_time,
    "web_search": web_search,
    "knowledge_search": knowledge_query,
    "batch_web_search": batch_web_search,
    "read_file": read_file,
    "write_file": write_file,
    "export_data": export_data,
    "get_gold_price": get_gold_price,
    "add_todo": add_todo,
    "list_todo": list_todo,
    "finish_todo": finish_todo,
    "delete_todo": delete_todo,
    "add_expense": add_expense,
    "list_expense": list_expense,
    "add_alarm": add_alarm,
    "list_alarms": list_alarms,
    "delete_alarm": delete_alarm,
    "clean_expired_alarms": clean_expired_alarms,
    "run_skill": run_skill,
    "list_skills": list_skills,
    "reload_skills": reload_skills,
    "import_skills_from_path": import_skills_from_path,
}

__all__ = ["TOOLS_MAP", "start_alarm_thread"]
