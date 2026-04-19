import json
import threading
from datetime import datetime, timedelta
from config import DATA_DIR, USER_NAME
from tools.common_utils import export_data

ACCOUNT_FILE = DATA_DIR / "account.json"
_file_lock = threading.Lock()

def _load_account() -> list:
    with _file_lock:
        if ACCOUNT_FILE.exists():
            with open(ACCOUNT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

def _save_account(account_list: list):
    with _file_lock:
        with open(ACCOUNT_FILE, "w", encoding="utf-8") as f:
            json.dump(account_list, f, ensure_ascii=False, indent=2)

def add_expense(amount: float, category: str, note: str = "") -> str:
    account_list = _load_account()
    new_expense = {
        "id": len(account_list) + 1,
        "amount": float(amount),
        "category": category,
        "note": note,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    account_list.append(new_expense)
    _save_account(account_list)
    return f"{USER_NAME}，消费已记录💰：{category} {amount}元 | 备注：{note if note else '无'}"

def list_expense(month: str = None) -> str:
    account_list = _load_account()
    now = datetime.now()

    if month == "上个月":
        month = (now - timedelta(days=30)).strftime("%Y-%m")
    elif month == "昨天":
        month = (now - timedelta(days=1)).strftime("%Y-%m")
    elif not month:
        month = now.strftime("%Y-%m")

    monthly_expense = [e for e in account_list if e["time"].startswith(month)]
    if not monthly_expense:
        return f"{USER_NAME}，{month}暂无消费记录哦～"

    category_sum = {}
    total = 0.0
    for e in monthly_expense:
        amt = float(e["amount"])
        total += amt
        category_sum[e["category"]] = category_sum.get(e["category"], 0.0) + amt

    result = f"{USER_NAME}，{month}消费统计📊：\n总支出：{total:.2f}元\n\n分类明细：\n"
    for cat, amt in sorted(category_sum.items(), key=lambda x: x[1], reverse=True):
        result += f"• {cat}：{amt:.2f}元（占比{amt/total*100:.1f}%）\n"
    result += "\n详细记录：\n"
    for e in monthly_expense:
        result += f"{e['id']}. {e['time']} | {e['category']} {e['amount']:.2f}元 | {e['note']}\n"

    export_data(monthly_expense, f"消费统计_{month}", "csv")
    return result
