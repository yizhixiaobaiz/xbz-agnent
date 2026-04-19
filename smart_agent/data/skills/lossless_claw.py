def execute(*args, **kwargs):
    """lossless_claw

---
name: lossless-claw
description: Configure, diagnose, and use lossless-claw effectively in OpenClaw, with emphasis on key settings, summary health, and recall-tool usage.
---

# Lossless Claw

Use this skill when the task is about operating, tuning, or debugging the `lossless-claw` OpenClaw plugin.

Start here:

1. Confirm whether the user needs configuration help, diagnostics, recall-tool guidance, or session-lifecycle guidance.
2. If they need a quick health check, tell them to run `/lossl...
    """
    try:
        return "lossless_claw 技能\n\n---\nname: lossless-claw\ndescription: Configure, diagnose, and use lossless-claw effectively in OpenClaw, with emphasis on key settings, summary health, and recall-tool usage.\n---\n\n# Lossless Claw\n\nUse this skill when the task is about operating, tuning, or debugging the `lossless-claw` OpenClaw plugin.\n\nStart here:\n\n1. Confirm whether the user needs configuration help, diagnostics, recall-tool guidance, or session-lifecycle guidance.\n2. If they need a quick health check, tell them to run `/lossl..."
    except Exception as e:
        return f"技能执行失败: {{e}}"
