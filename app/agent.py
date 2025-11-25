from google.adk.agents import Agent, SequentialAgent
from google.adk.tools import FunctionTool
from google.adk.tools.google_search_tool import google_search

try:  
    from app.tools import (
        fetch_webpage_content,
        resolve_input,
        get_match_outcomes,
    )
except ModuleNotFoundError:
    from tools import (
        fetch_webpage_content,
        resolve_input,
        get_match_outcomes,
    )

GEMINI_FLASH = "gemini-2.5-flash"
GEMINI_3 = "gemini-3-pro-preview"
INGREDIENTS_FILE = "ingredients.txt"

input_resolver_agent = Agent(
    model=GEMINI_FLASH,
    name="input_resolver_agent",
    instruction="""
    You are an input pre-processor.
    1. Check if the user input is a file path (e.g., ends in .txt).
    2. If it is, use `resolve_input` to get the content.
    3. If it is standard text, use it as is.
    4. Output the raw text content of the ingredients/request.
    """,
    tools=[FunctionTool(resolve_input)],
    output_key="resolved_user_text",
)

main_ingredients_agent = Agent(
    model=GEMINI_FLASH,
    name="main_ingredients_agent",
    instruction="""
    Analyse the provided text. It will contain a list of ingredients or a user request about food.
    
    1. Identify all available ingredients.
    2. Select 1-3 'key' ingredients that form the base of a solid meal (e.g. proteins, main vegetables).
    3. Return strictly a JSON list of strings.
    
    Example Output:
    [ "tomatoes", "salt", "tofu" ]
    """,
    output_key="main_ingredients",
)

recipe_research_agent = Agent(
    model=GEMINI_FLASH,
    name="recipe_research_agent",
    instruction="""
    You are a specialised recipe research agent.
    
    ## Input
    Use the key ingredients found here: ${main_ingredients_agent.main_ingredients}
    
    ## Task
    1. Build a search query with these ingredients + "recipe".
    2. Call `Google Search`.
    3. Select EXACTLY ONE URL starting with "http".
    
    ## Output format
    Return ONLY a JSON array containing the single URL string.
    Example: ["https://example.com/my-recipe"]
    """,
    tools=[google_search],
    output_key="suggested_recipe_url",
)

recipe_ingredient_agent = Agent(
    name="recipe_ingredient_agent",
    model=GEMINI_FLASH,
    instruction="""
    You are a recipe ingredient extraction agent.
    
    ## Input
    You will receive a JSON list containing a URL from the previous agent:
    ${recipe_research.suggested_recipe_url}
    
    ## Task
    1. Parse the JSON to get the actual URL string.
    2. Call `fetch_webpage_content` with that URL.
    3. Extract all ingredient lines.
    
    ## Output
    Return a JSON array of strings representing the recipe ingredients.
    """,
    tools=[FunctionTool(fetch_webpage_content)],
    output_key="recipe_ingredients",
)

recipe_ranking_agent = Agent(
    name="recipe_ranking_agent",
    model=GEMINI_FLASH,
    description="Compares ingredients and returns structured match data.",
    instruction="""
    You are a logic agent. Do not chat. return Data only.

    ## Context
    1. User Ingredients: ${input_resolver_agent.resolved_user_text}
    2. Recipe Ingredients: ${recipe_ingredient_agent.recipe_ingredients}

    ## Task
    1. Identify which user ingredients match the recipe.
    2. Identify which recipe ingredients are missing.
    3. Return a JSON object.

    ## Output Format
    {
        "matched": ["list", "of", "strings"],
        "missing": ["list", "of", "strings"],
    }
    """,
    tools=[FunctionTool(get_match_outcomes)], 
    output_key="match_data",
)

display_agent = Agent(
    name="display_agent",
    model=GEMINI_FLASH, # You might use a Pro model here for better formatting if budget allows
    description="Formats the final output for the user.",
    instruction="""
    You are the final presentation agent. 
    Your goal is to present a clean, readable recipe card to the user using British English.

    ## Data Sources
    - Recipe URL: ${recipe_research.suggested_recipe_url}
    - Match Data: ${recipe_ranking_agent.match_data}

    ## formatting Instructions
    Create a Markdown summary:
    1. **Headline**: A fun title based on the recipe.
    2. **The Link**: clearly display the Recipe URL.
    4. **You Need**: List the items from the 'missing' list in the data.
    5. **Your Have**: List the items from the 'matched' list in the data.

    """,
    output_key="final_display",
)

recipe_pipeline = SequentialAgent(
    name="recipe_pipeline",
    description="End-to-end recipe selection and ingredient matching.",
    sub_agents=[
        input_resolver_agent,
        main_ingredients_agent,
        recipe_research_agent,
        recipe_ingredient_agent,
        recipe_ranking_agent,
        display_agent,
    ],
)

root_agent = recipe_pipeline