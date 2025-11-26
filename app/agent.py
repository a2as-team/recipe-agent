from google.adk.agents import Agent, SequentialAgent
from google.adk.tools import FunctionTool
from app.search_agent import recipe_verification_loop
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

input_agent = Agent(
    model=GEMINI_FLASH,
    name="input_agent",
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

recipe_ingredient_agent = Agent(
    name="recipe_ingredient_agent",
    model=GEMINI_FLASH,
    instruction="""
    You are a recipe ingredient extraction agent.
    
    ## Input
    You will receive a JSON object from the previous validation step:
    ${url_critic_agent.validation_result}
    
    This object contains the approved URL in the field "url".

    ## Task
    1. Read the "url" field from the validation_result.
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
    1. User Ingredients: ${input_agent.resolved_user_text}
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
    - Recipe URL: ${url_critic_agent.validation_result.url}
    - Match Data: ${recipe_ranking_agent.match_data}

    ## formatting Instructions
    Create a Markdown summary:
    1. **Headline**: Recipe Title.
    2. **Link**: clearly display the Recipe URL.
    4. **Core Ingredients**: List the items from the 'matched' list in the data.
    5. **Other Ingredients**: List the items from the 'missing' list in the data.
    

    """,
    output_key="final_display",
)

recipe_pipeline = SequentialAgent(
    name="recipe_pipeline",
    description="End-to-end recipe selection and ingredient matching.",
    sub_agents=[
        input_agent,
        main_ingredients_agent,
        recipe_verification_loop,
        recipe_ingredient_agent,
        recipe_ranking_agent,
        display_agent,
    ],
)


root_agent = recipe_pipeline