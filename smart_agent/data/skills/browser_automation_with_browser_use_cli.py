def execute(*args, **kwargs):
    """browser_automation_with_browser_use_cli

---
name: browser-use
description: Automates browser interactions for web testing, form filling, screenshots, and data extraction. Use when the user needs to navigate websites, interact with web pages, fill forms, take screenshots, or extract information from web pages.
allowed-tools: Bash(browser-use:*)
---

# Browser Automation with browser-use CLI

The `browser-use` command provides fast, persistent browser automation. A background daemon keeps the browser open across commands, giving ~50ms l...
    """
    try:
        return "browser_automation_with_browser_use_cli 技能\n\n---\nname: browser-use\ndescription: Automates browser interactions for web testing, form filling, screenshots, and data extraction. Use when the user needs to navigate websites, interact with web pages, fill forms, take screenshots, or extract information from web pages.\nallowed-tools: Bash(browser-use:*)\n---\n\n# Browser Automation with browser-use CLI\n\nThe `browser-use` command provides fast, persistent browser automation. A background daemon keeps the browser open across commands, giving ~50ms l..."
    except Exception as e:
        return f"技能执行失败: {{e}}"
