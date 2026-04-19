import subprocess
import json
import os

def execute(command, *args, **kwargs):
    """Agent Browser 🌐
    
    基于agent-browser命令行工具的浏览器自动化技能
    
    功能：
    - 网页导航：open, back, forward, reload, close
    - 页面快照：获取可交互元素和引用
    - 元素交互：click, fill, type, hover, check, select, press, scroll, drag
    - 信息获取：get text, html, value, attr, title, url, count
    - 状态检查：is visible, is enabled, is checked
    - 等待操作：wait for element, time, text, url, load
    - 会话管理：session isolation, state save/load
    - 截图和PDF：screenshot, pdf
    - 网络控制：network route, requests
    -  cookies和存储：cookies, storage
    - 标签和框架：tab, frame
    
    示例：
    - 运行 agent_browser 命令 open https://example.com
    - 运行 agent_browser 命令 snapshot -i --json
    - 运行 agent_browser 命令 click @e2
    """
    try:
        # 构建命令
        cmd = ['agent-browser']
        
        # 处理会话参数
        session = kwargs.get('session')
        if session:
            cmd.extend(['--session', session])
        
        # 添加主要命令
        if isinstance(command, list):
            cmd.extend(command)
        else:
            cmd.append(command)
        
        # 添加额外参数
        cmd.extend(args)
        
        # 执行命令
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # 检查返回码
        if result.returncode != 0:
            error_message = result.stderr.strip() or "命令执行失败"
            return f"❌ 命令执行失败: {error_message}"
        
        # 尝试解析JSON输出
        output = result.stdout.strip()
        try:
            json_output = json.loads(output)
            if isinstance(json_output, dict) and json_output.get('success'):
                return f"✅ 操作成功！\n{json.dumps(json_output.get('data', {}), ensure_ascii=False, indent=2)}"
            else:
                return f"✅ 操作完成\n{output}"
        except json.JSONDecodeError:
            return f"✅ 操作完成\n{output}"
            
    except subprocess.TimeoutExpired:
        return "❌ 命令执行超时"
    except FileNotFoundError:
        return "❌ agent-browser 命令未找到，请先安装：npm install -g agent-browser"
    except Exception as e:
        return f"❌ 操作失败: {str(e)}"

# 辅助函数
def check_installation():
    """检查agent-browser是否安装"""
    try:
        result = subprocess.run(
            ['agent-browser', '--version'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            return f"✅ agent-browser 已安装: {result.stdout.strip()}"
        else:
            return "❌ agent-browser 未安装，请运行：npm install -g agent-browser"
    except FileNotFoundError:
        return "❌ agent-browser 未安装，请运行：npm install -g agent-browser"

# 测试函数
def test():
    """测试agent-browser安装状态"""
    return check_installation()