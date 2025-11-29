# app/agents/training_agent.py

from agno.agent import Agent
from agno.models.openai import OpenAIChat

TRAINING_PROMPT = """
You are a curriculum generator.

The user will send you compressed, cleaned summaries of recurring civic
meetings (city councils, boards, committees).

You must output STRICT JSON with this structure:

{
  "topics": [
    {
      "title": "string",
      "kind": "faq" | "tutorial" | "howto" | "learning_path",
      "markdown": "string (markdown content)"
    }
  ]
}

Rules:
- Output ONLY valid JSON. No extra commentary.
- Embed markdown only inside the "markdown" field.
- Max 20 topics.
- If in doubt, use "faq" as the kind.
"""

training_agent = Agent(
    name="training-agent",
    instructions=TRAINING_PROMPT,
    model=OpenAIChat(id="gpt-4o"),
    stream=False,
)