import os
import logging
from datetime import datetime, timedelta
from config import LOG_DIR

# 确保日志目录存在
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# 清理过期日志（超过7天）
def clean_expired_logs():
    """清理超过7天的日志文件"""
    for filename in os.listdir(LOG_DIR):
        if filename.startswith('agent_') and filename.endswith('.log'):
            filepath = os.path.join(LOG_DIR, filename)
            file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
            if datetime.now() - file_time > timedelta(days=7):
                os.remove(filepath)
                print(f"已删除过期日志: {filename}")

# 清理过期日志
clean_expired_logs()

# 配置日志（使用追加模式，每天一个日志文件）
log_filename = os.path.join(LOG_DIR, f"agent_{datetime.now().strftime('%Y%m%d')}.log")

# 检查是否已存在handler
logger = logging.getLogger('agent_logger')
if not logger.handlers:
    # 配置文件handler（追加模式）
    file_handler = logging.FileHandler(log_filename, mode='a', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    
    # 只添加文件handler，不添加控制台handler
    logger.addHandler(file_handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False

def log_startup():
    """记录启动日志"""
    logger.info("==============================")
    logger.info("Agent启动")
    logger.info(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("==============================")

def log_shutdown():
    """记录关闭日志"""
    logger.info("==============================")
    logger.info("Agent关闭")
    logger.info(f"关闭时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("==============================")

def log_user_input(user_input):
    """记录用户输入"""
    logger.info(f"用户输入: {user_input}")

def log_agent_response(response):
    """记录Agent响应"""
    logger.info(f"Agent响应: {response}")

def log_error(error_message):
    """记录错误信息"""
    logger.error(f"错误: {error_message}")

def log_info(info_message):
    """记录信息"""
    logger.info(f"信息: {info_message}")
