def execute(*args, **kwargs):
    """agent_browser_skill

---
name: agent-browser
description: Headless browser automation CLI optimized for AI agents with accessibility tree snapshots and ref-based element selection
metadata: {\"clawdbot\":{\"emoji\":\"🌐\",\"requires\":{\"commands\":[\"agent-browser\"]},\"homepage\":\"https://github.com/vercel-labs/agent-browser\"}}
---

# Agent Browser Skill

Fast browser automation using accessibility tree snapshots with refs for deterministic element selection.

## Why Use This Over Built-in Browser Tool

**Use agent-browser when:...
    """
    try:
        return "agent_browser_skill 技能\n\n---\nname: agent-browser\ndescription: Headless browser automation CLI optimized for AI agents with accessibility tree snapshots and ref-based element selection\nmetadata: {\"clawdbot\":{\"emoji\":\"🌐\",\"requires\":{\"commands\":[\"agent-browser\"]},\"homepage\":\"https://github.com/vercel-labs/agent-browser\"}}\n---\n\n# Agent Browser Skill\n\nFast browser automation using accessibility tree snapshots with refs for deterministic element selection.\n\n## Why Use This Over Built-in Browser Tool\n\n**Use agent-browser when:..."
    except Exception as e:
        return f"技能执行失败: {{e}}"
