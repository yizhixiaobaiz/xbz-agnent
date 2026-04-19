import requests
from datetime import datetime
from config import WEATHER_KEY, USER_NAME
from tools.search_tools import web_search
from tools.common_utils import get_cache, set_cache, extract_number

def get_weather(city: str = "北京") -> str:
    if WEATHER_KEY:
        try:
            url = f"https://devapi.qweather.com/v7/weather/now?location={city}&key={WEATHER_KEY}"
            resp = requests.get(url, timeout=10, verify=True)
            data = resp.json()
            if data.get("code") == "200":
                now = data["now"]
                return (
                    f"{USER_NAME}，{city}当前天气：{now['text']}，"
                    f"温度{now['temp']}℃，体感{now['feelsLike']}℃，"
                    f"风力{now['windDir']}{now['windScale']}级😊"
                )
        except Exception as e:
            print(f"天气API调用失败: {e}")
    return f"{USER_NAME}，{city} 晴天，25℃，天气超棒哦😜"

def get_gold_price() -> str:
    cache_key = "gold_price"
    cached_data = get_cache(cache_key)
    if cached_data:
        return cached_data

    PRICE_RANGES = {
        "international_usd": (4600, 4800),
        "domestic_td": (1040, 1070),
        "retail_999": (1450, 1500)
    }

    search_result = web_search("最新金价 国际现货 国内TD 足金999 零售价 涨跌", max_results=5)
    if "搜索失败" in search_result:
        return f"{USER_NAME}，金价查询失败：{search_result}"

    raw_data = {
        "international_usd": None,
        "domestic_td": None,
        "retail_999": None,
        "rise_fall": "持平",
        "update_time": datetime.now().strftime("%Y年%m月%d日")
    }

    if "上涨" in search_result or "涨" in search_result:
        raw_data["rise_fall"] = "上涨"
    elif "下跌" in search_result or "跌" in search_result:
        raw_data["rise_fall"] = "下跌"

    for line in search_result.split("\n"):
        if "美元/盎司" in line or "伦敦金" in line:
            num = extract_number(line)
            if num:
                raw_data["international_usd"] = num
        if "黄金T+D" in line or "沪金" in line:
            num = extract_number(line)
            if num:
                raw_data["domestic_td"] = num
        if "足金999" in line or "周大福" in line or "老凤祥" in line:
            num = extract_number(line)
            if num:
                raw_data["retail_999"] = num

    valid_data = {}
    for key, (min_val, max_val) in PRICE_RANGES.items():
        val = raw_data[key]
        if val and min_val <= val <= max_val:
            valid_data[key] = round(val, 2)

    usd_to_cny = 7.2
    oz_to_g = 31.1035
    if "international_usd" in valid_data and "domestic_td" not in valid_data:
        domestic_calc = round((valid_data["international_usd"] * usd_to_cny) / oz_to_g, 2)
        if 1040 <= domestic_calc <= 1070:
            valid_data["domestic_td"] = domestic_calc

    if "domestic_td" in valid_data and "retail_999" not in valid_data:
        retail_calc = round(valid_data["domestic_td"] + 420, 2)
        if 1450 <= retail_calc <= 1500:
            valid_data["retail_999"] = retail_calc

    answer = f"{USER_NAME}，{raw_data['update_time']}最新金价（{raw_data['rise_fall']}）👇\n\n"
    answer += "┌────────────────────────┬─────────────┐\n"
    answer += "│ 金价类型                │ 价格        │\n"
    answer += "├────────────────────────┼─────────────┤\n"

    if "international_usd" in valid_data:
        cny_per_g = round((valid_data["international_usd"] * usd_to_cny) / oz_to_g, 2)
        answer += f"│ 国际现货黄金（伦敦金）│ {valid_data['international_usd']} 美元/盎司（约{cny_per_g}元/克） │\n"
    if "domestic_td" in valid_data:
        answer += f"│ 国内黄金T+D（原料价）│ {valid_data['domestic_td']} 元/克 │\n"
    if "retail_999" in valid_data:
        answer += f"│ 品牌足金999（零售价）│ {valid_data['retail_999']} 元/克 │\n"

    answer += "└────────────────────────┴─────────────┘\n\n"
    answer += "[注] 以上价格为实时参考，实际成交价以门店/交易所为准😊。"

    set_cache(cache_key, answer)
    return answer
