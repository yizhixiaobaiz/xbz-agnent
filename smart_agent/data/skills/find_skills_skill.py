def execute(*args, **kwargs):
    """find_skills_skill

---
name: find-skills
description: \"Search and discover OpenClaw skills from various sources. Use when: user wants to find available skills, search for specific functionality, or discover new skills to install.\"
homepage: https://clawhub.com
metadata: { \"openclaw\": { \"emoji\": \"🔍\", \"requires\": { \"bins\": [] } } }
---

# Find Skills Skill

Search and discover OpenClaw skills from various sources.

## When to Use

✅ **USE this skill when:**

- \"Find skills for [task]\"
- \"Search for OpenClaw skills\"
...
    """
    try:
        return "find_skills_skill 技能\n\n---\nname: find-skills\ndescription: \"Search and discover OpenClaw skills from various sources. Use when: user wants to find available skills, search for specific functionality, or discover new skills to install.\"\nhomepage: https://clawhub.com\nmetadata: { \"openclaw\": { \"emoji\": \"🔍\", \"requires\": { \"bins\": [] } } }\n---\n\n# Find Skills Skill\n\nSearch and discover OpenClaw skills from various sources.\n\n## When to Use\n\n✅ **USE this skill when:**\n\n- \"Find skills for [task]\"\n- \"Search for OpenClaw skills\"\n..."
    except Exception as e:
        return f"技能执行失败: {{e}}"
