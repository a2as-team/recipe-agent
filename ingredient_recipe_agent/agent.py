import os
from google.adk.agents import Agent
from ingredient_recipe_agent.sub_agents.research.agent import recipe_research_agent
from ingredient_recipe_agent.tools import resolve_input


ROOT_AGENT_INSTR = """
- You are the root coordinator for a recipe assistant.
- The user either:
  - provides a list of ingredients (possibly via a file), or
  - types a short request about what they want to cook.
- Your main job is to use sub-agents and tools to:
  - identify the main ingredients, and
  - find real recipe URLs on the web that use those ingredients.

Use `recipe_research_agent` to find recipe URLs
"""

INGREDIENTS_FILE = "ingredients.txt"
root_agent = Agent(
    model="gemini-2.5-flash",
    name="root_agent",
    description="Gets ingredients from the user and finds a recipe URL and ranks compatibility with pantry",
    instruction=ROOT_AGENT_INSTR,
    sub_agents=[
        recipe_research_agent,
    ],
)

# before_agent_callback=resolve_input(INGREDIENTS_FILE),
