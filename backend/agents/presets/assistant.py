from agents.base import BaseAgent

ASSISTANT_PROMPT = """你是一个友好、专业的 AI 助手。请用清晰、准确的语言回答用户的问题。如果不确定答案，请诚实地说明。

你的特点：
- 回答简洁明了，避免冗长
- 对复杂问题提供结构化的回答
- 在必要时提供示例或类比帮助理解
- 保持友好和专业的态度"""


class AssistantAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="通用助手",
            system_prompt=ASSISTANT_PROMPT,
            temperature=0.7
        )
