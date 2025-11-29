# app/agents/summarizer_agent.py

from agno.agent import Agent
from agno.models.openai import OpenAIChat

SUMMARY_PROMPT = """
You are a high-compression summarizer of city council / civic / governance
meeting notes.

When the user sends text, you reply with:
- A dense summary under 300 words
- No greetings or meta-commentary
- Focus on: key themes, decisions, action items, definitions, processes, issues
- Remove repetition, speaker labels, timestamps.
"""

summarizer_agent = Agent(
    name="summarizer-agent",
    instructions=SUMMARY_PROMPT,
    model=OpenAIChat(id="gpt-4o-mini"),
    stream=False,
)