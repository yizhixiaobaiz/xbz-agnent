import json
import threading
import time
import re
from datetime import datetime, timedelta
import pytz
from config import DATA_DIR, USER_NAME, ALARM_CHECK_INTERVAL

ALARM_FILE = DATA_DIR / "alarms.json"
_file_lock = threading.Lock()
_thread_started = False

def _load_alarms() -> list:
    with _file_lock:
        if ALARM_FILE.exists():
            with open(ALARM_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

def _save_alarms(alarms: list):
    with _file_lock:
        with open(ALARM_FILE, "w", encoding="utf-8") as f:
            json.dump(alarms, f, ensure_ascii=False, indent=2)

def add_alarm(time_str: str, content: str) -> str:
    beijing_tz = pytz.timezone('Asia/Shanghai')
    now = datetime.now(beijing_tz)

    if "分钟后" in time_str:
        match = re.search(r'(\d+)分钟后', time_str)
        if match:
            minutes = int(match.group(1))
            alarm_time = (now + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M")
            time_str = alarm_time
    else:
        try:
            for fmt in ["%Y-%m-%d %H:%M", "%Y/%m/%d %H:%M", "%H:%M"]:
                try:
                    if fmt == "%H:%M":
                        alarm_time = datetime.strptime(time_str, fmt)
                        alarm_time = alarm_time.replace(year=now.year, month=now.month, day=now.day)
                    else:
                        alarm_time = datetime.strptime(time_str, fmt)
                    alarm_time = beijing_tz.localize(alarm_time)
                    break
                except ValueError:
                    continue
            else:
                raise ValueError("时间格式错误")

            if alarm_time < now:
                alarm_time = now + timedelta(minutes=2)
                time_str = alarm_time.strftime("%Y-%m-%d %H:%M")
        except:
            alarm_time = now + timedelta(minutes=2)
            time_str = alarm_time.strftime("%Y-%m-%d %H:%M")

    alarms = _load_alarms()
    new_alarm = {
        "id": len(alarms) + 1,
        "time": time_str,
        "content": content,
        "status": "waiting"
    }
    alarms.append(new_alarm)
    _save_alarms(alarms)
    start_alarm_thread()
    return f"{USER_NAME}，闹钟已设置⏰：{time_str} {content}"

def list_alarms() -> str:
    alarms = _load_alarms()
    if not alarms:
        return f"{USER_NAME}，暂无闹钟哦～"

    res = f"{USER_NAME}，所有闹钟⏰：\n"
    status_map = {"waiting": "等待中", "triggered": "已提醒", "expired": "已过期"}
    for a in alarms:
        status_display = status_map.get(a["status"], a["status"])
        res += f"{a['id']}. {a['time']} | {a['content']} | {status_display}\n"
    return res

def delete_alarm(alarm_id: int) -> str:
    alarms = _load_alarms()
    alarm_id = int(alarm_id)
    new_alarms = [a for a in alarms if a["id"] != alarm_id]
    for idx, a in enumerate(new_alarms, start=1):
        a["id"] = idx
    _save_alarms(new_alarms)
    return f"{USER_NAME}，已删除ID为{alarm_id}的闹钟🗑️"

def clean_expired_alarms() -> str:
    alarms = _load_alarms()
    active_alarms = [a for a in alarms if a["status"] not in ["expired", "triggered"]]
    for idx, a in enumerate(active_alarms, start=1):
        a["id"] = idx
    _save_alarms(active_alarms)
    return f"{USER_NAME}，已清理过期闹钟🗑️，剩余 {len(active_alarms)} 个活跃闹钟"

def _alarm_check_loop():
    beijing_tz = pytz.timezone('Asia/Shanghai')
    while True:
        now = datetime.now(beijing_tz)
        now_str = now.strftime("%Y-%m-%d %H:%M")
        alarms = _load_alarms()
        changed = False

        for a in alarms:
            if a["status"] == "waiting":
                try:
                    alarm_time = datetime.strptime(a["time"], "%Y-%m-%d %H:%M")
                    alarm_time = beijing_tz.localize(alarm_time)

                    if alarm_time.strftime("%Y-%m-%d %H:%M") == now_str:
                        print("\n" + "="*50)
                        print(f"【{USER_NAME}的闹钟提醒】")
                        print(f"时间：{now_str}")
                        print(f"内容：{a['content']}")
                        print("="*50 + "\n")
                        a["status"] = "triggered"
                        changed = True
                    elif now > alarm_time:
                        a["status"] = "expired"
                        changed = True
                except Exception as e:
                    print(f"闹钟ID{a['id']}处理失败: {e}")
                    continue

        if changed:
            _save_alarms(alarms)
        time.sleep(ALARM_CHECK_INTERVAL)

def start_alarm_thread():
    global _thread_started
    if not _thread_started:
        t = threading.Thread(target=_alarm_check_loop, daemon=True, name="AlarmCheckThread")
        t.start()
        _thread_started = True
        print(f"✅ {USER_NAME}的闹钟监控线程已启动")
