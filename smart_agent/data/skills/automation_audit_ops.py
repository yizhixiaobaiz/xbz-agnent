def execute(*args, **kwargs):
    """automation_audit_ops

---
name: automation-audit-ops
description: Evidence-first automation inventory and overlap audit workflow for ECC. Use when the user wants to know which jobs, hooks, connectors, MCP servers, or wrappers are live, broken, redundant, or missing before fixing anything.
origin: ECC
---

# Automation Audit Ops

Use this when the user asks what automations are live, which jobs are broken, where overlap exists, or what tooling and connectors are actually doing useful work right now.

This is an audit-...
    """
    try:
        return "automation_audit_ops 技能\n\n---\nname: automation-audit-ops\ndescription: Evidence-first automation inventory and overlap audit workflow for ECC. Use when the user wants to know which jobs, hooks, connectors, MCP servers, or wrappers are live, broken, redundant, or missing before fixing anything.\norigin: ECC\n---\n\n# Automation Audit Ops\n\nUse this when the user asks what automations are live, which jobs are broken, where overlap exists, or what tooling and connectors are actually doing useful work right now.\n\nThis is an audit-..."
    except Exception as e:
        return f"技能执行失败: {{e}}"
