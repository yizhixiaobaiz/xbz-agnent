def execute(*args, **kwargs):
    """tavily_search

---
name: tavily-search
description: Web search using Tavily\'s LLM-optimized API. Returns relevant results with content snippets, scores, and metadata.
homepage: https://tavily.com
metadata: {\"openclaw\":{\"emoji\":\"🔍\",\"requires\":{\"bins\":[\"node\"],\"env\":[\"TAVILY_API_KEY\"]},\"primaryEnv\":\"TAVILY_API_KEY\"}}
---

# Tavily Search

Search the web and get relevant results optimized for LLM consumption.

## Authentication

Get your API key at https://tavily.com and add to your OpenClaw config:

```json
{
  ...
    """
    try:
        return "tavily_search 技能\n\n---\nname: tavily-search\ndescription: Web search using Tavily\'s LLM-optimized API. Returns relevant results with content snippets, scores, and metadata.\nhomepage: https://tavily.com\nmetadata: {\"openclaw\":{\"emoji\":\"🔍\",\"requires\":{\"bins\":[\"node\"],\"env\":[\"TAVILY_API_KEY\"]},\"primaryEnv\":\"TAVILY_API_KEY\"}}\n---\n\n# Tavily Search\n\nSearch the web and get relevant results optimized for LLM consumption.\n\n## Authentication\n\nGet your API key at https://tavily.com and add to your OpenClaw config:\n\n```json\n{\n  ..."
    except Exception as e:
        return f"技能执行失败: {{e}}"
