from google.adk.agents import Agent, LlmAgent
# SequentialAgent, ParallelAgent, LoopAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.tools import AgentTool, google_search
from google.genai import types
from tools import load_ingredients, match_recipe_ingredients, fetch_webpage_content
import os
from dotenv import load_dotenv, find_dotenv

# Load GOOGLE_API_KEY from the project .env before constructing Gemini models.
load_dotenv(find_dotenv())
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    raise RuntimeError('Set GOOGLE_API_KEY in your .env before running this notebook.')


retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504], # Retry on these HTTP errors
)

recipe_research_agent = Agent(
    name="RecipeResearchAgent",
    model="gemini-2.5-flash-lite", 
    instruction="""You are a specialised research agent. 
    Your job is to use the `Google Search` tool to find 2-3 recipe URLs 
    that contain the specified ingredients""",
    tools=[google_search],
    description="Finds URLs of recipes containing specific ingredients."
)



recipe_summary_agent = Agent(
    name="RecipeSummaryAgent",
    model="gemini-2.5-flash-lite",
    instruction="""Read the provided recipe text. 
    Create a concise summary as a bulleted list of ingredients.
    Do not include instructions, only the ingredient list.""",
    tools=[fetch_webpage_content], 
    description="Summarises a recipe URL or text into a list of ingredients."
)


recipe_agent = LlmAgent(
    name="RecipeManager",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    instruction="""You are a smart recipe assistant.
    
    Your goal is to find the best recipe for a user based on their available ingredients.
    
    Follow this detailed plan:
    1. Call `RecipeResearchAgent` to find a list of recipe URLs based on specified ingredients
    2. For each promising URL found:
       a. Use `RecipeSummaryAgent` to get the ingredient list from the URL.
       b. Use `match_recipe_ingredients` to compare the recipe's list against the user's available ingredients.
    3. Recommend the single best recipe that has the highest match score.
    """,
    tools=[
        load_ingredients, 
        match_recipe_ingredients,
        AgentTool(agent=recipe_research_agent), 
        AgentTool(agent=recipe_summary_agent), 
        ],
)


