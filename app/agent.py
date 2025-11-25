from google.adk.agents import Agent, SequentialAgent, LoopAgent
from google.adk.tools import FunctionTool
from google.adk.tools.google_search_tool import google_search
from google.adk.tools.tool_context import ToolContext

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
MAX_LOOP_ITERATIONS = 3

def exit_loop(tool_context: ToolContext, url: str):
    """
    Called when a valid recipe URL is found.
    Escalates to stop the LoopAgent and returns the approved URL.
    """
    print(f"[exit_loop] Approved recipe URL: {url}")
    tool_context.actions.escalate = True
    return {
        "status": "approved",
        "url": url,
    }

recipe_search_agent = Agent(
    model=GEMINI_FLASH,
    name="recipe_search_agent",
    instruction="""
You are a focused recipe URL finder.

## Inputs

- Main ingredients: ${main_ingredients_agent.main_ingredients}
- Previously rejected URLs: ${url_critic_agent.rejected_urls}

## Task

1. Create a short Google search query that combines the main ingredients and the word "recipe".
2. Call the `google_search` tool with this query.
3. From the search results, choose ONE URL that:
   - Looks like a single concrete recipe page (not a list of many recipes),
   - Is not a video-only page,
   - Is not already in `Previously rejected URLs`.

## Output

Return strictly a JSON array with ONE string: the chosen URL.

Example:
[
  "https://www.bbcgoodfood.com/recipes/example"
]

Only output the JSON array, nothing else.
""",
    tools=[google_search],
    output_key="candidate_url",
)

url_critic_agent = Agent(
    model=GEMINI_FLASH,
    name="url_critic_agent",
    instruction="""
You are a simple Quality Control agent that decides whether a candidate URL is a usable recipe.

## Inputs

- Candidate URL (JSON array with one string): ${recipe_search_agent.candidate_url}
- Previously rejected URLs: ${url_critic_agent.rejected_urls}

Treat the candidate as:
- The first (and only) element of the JSON array.

## Steps

1. Use the first element of the candidate URL array as the URL.
2. Call `fetch_webpage_content` on this URL.
3. Inspect the returned text and decide if this page is a **single recipe page**:
   - It SHOULD contain:
     - An ingredients list, and
     - Cooking instructions / method (steps).

## If the URL is valid

- Call the `exit_loop` tool with the URL as argument.
- Do NOT output any JSON or text yourself (the tool result is enough).

## If the URL is NOT valid

Return a JSON object of the form:

{
  "rejected_urls": [ ... all previous rejected URLs plus this candidate URL ... ],
  "final_url": ""
}

Rules:
- When returning JSON yourself, only use the keys "rejected_urls" and "final_url".
- Do NOT add explanations or any extra fields.
""",
    tools=[
        FunctionTool(fetch_webpage_content),
        FunctionTool(exit_loop),
    ],
    output_key="validation_result",
)

recipe_verification_loop = LoopAgent(
    name="recipe_verification_loop",
    description="Iteratively searches for and validates a recipe URL.",
    sub_agents=[
        recipe_search_agent,
        url_critic_agent,
    ],
    max_iterations=MAX_LOOP_ITERATIONS,
)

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
        input_resolver_agent,
        main_ingredients_agent,
        recipe_verification_loop,
        recipe_ingredient_agent,
        recipe_ranking_agent,
        display_agent,
    ],
)


root_agent = recipe_pipeline