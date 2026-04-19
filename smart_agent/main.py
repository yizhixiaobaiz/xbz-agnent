import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from config import validate_config, USER_NAME
from tools import start_alarm_thread
from tools.log_utils import log_startup, log_shutdown, log_user_input, log_agent_response, log_error, log_info
from core import agent_run

def main():
    # 记录启动日志
    log_startup()
    
    config_error = validate_config()
    if config_error:
        error_message = f"启动失败：{config_error}"
        print(f"❌ {error_message}")
        log_error(error_message)
        log_shutdown()
        return

    start_alarm_thread()

    welcome_message = f"\n=== 🌟 {USER_NAME}的智能生活Agent（模块化最终版）🌟 ==="
    print(welcome_message)
    log_info(welcome_message)
    
    core_abilities = "📌 核心能力："
    print(core_abilities)
    log_info(core_abilities)
    
    abilities = [
        "  ✅ 知识查询：诗词释义、英语翻译、星座科普、百科问答",
        "  ✅ 生活服务：天气、金价、房价查询",
        "  ✅ 效率工具：待办、记账、闹钟管理",
        "  ✅ 网络调查：批量搜索、数据自动导出",
        "  ✅ 日常闲聊：情感陪伴、趣味互动"
    ]
    for ability in abilities:
        print(ability)
        log_info(ability)
    
    input_examples = "\n💡 输入示例："
    print(input_examples)
    log_info(input_examples)
    
    examples = [
        "  知识类：春眠不觉晓是什么意思 | 你好英语怎么说 | 狮子座有什么特点",
        "  生活类：查海口房价 | 查金价 | 北京天气",
        "  工具类：添加待办 晚上买牛奶 | 记录消费 20 餐饮 早餐"
    ]
    for example in examples:
        print(example)
        log_info(example)
    
    exit_info = "🚪 退出：输入 exit/quit/退出 即可结束程序\n"
    print(exit_info)
    log_info(exit_info)

    while True:
        try:
            user_input = input(f"{USER_NAME} > ").strip()
            log_user_input(user_input)
            
            if user_input.lower() in ["exit", "quit", "退出"]:
                goodbye_message = f"👋 {USER_NAME}，再见啦！下次有需要随时喊我～"
                print(goodbye_message)
                log_info(goodbye_message)
                log_shutdown()
                break
            if not user_input:
                prompt_message = f"😯 {USER_NAME}，你还没说要做什么呢～"
                print(prompt_message)
                log_info(prompt_message)
                continue
            agent_run(user_input)
        except KeyboardInterrupt:
            interrupt_message = f"\n👋 {USER_NAME}，你中断了对话，再见啦～"
            print(interrupt_message)
            log_info(interrupt_message)
            log_shutdown()
            break
        except Exception as e:
            error_message = f"程序出错：{str(e)[:100]}"
            print(f"❌ {error_message}")
            log_error(error_message)
            log_shutdown()
            break

if __name__ == "__main__":
    main()
