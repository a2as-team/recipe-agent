"""Recipe research agent """

from google.adk.agents import Agent
from google.adk.tools import AgentTool, google_search
from ingredient_recipe_agent.sub_agents.research import prompt
from ingredient_recipe_agent import types
from ingredient_recipe_agent.tools import retry_config
GEMINI_MODEL = "gemini-2.5-flash"

main_ingredients_agent = Agent(
    model=GEMINI_MODEL,
    name="main_ingredients_agent",
    instruction=prompt.INGREDIENT_CHOICE,
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
    output_key="main_ingredients",
    # output_schema=types.Ingredients,
)

recipe_research_agent = Agent(
    model=GEMINI_MODEL,
    name="recipe_url_agent",
    instruction=prompt.RECIPE_RESEARCH_INSTRUCTION,
    tools=[google_search, AgentTool(agent=main_ingredients_agent)],
    # output_schema=types.RecipeURLs
)

