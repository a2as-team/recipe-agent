from google.adk.agents import Agent, SequentialAgent
from google.adk.tools import FunctionTool
from google.adk.tools.google_search_tool import google_search

try:  # Allow running either via `app.agent` or local `agent`.
    from app.tools import (
        fetch_webpage_content,
        resolve_input_fn,
        get_match_outcomes,
    )
except ModuleNotFoundError:
    from tools import (
        fetch_webpage_content,
        resolve_input_fn,
        get_match_outcomes,
    )

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_ = "gemini-3-pro-preview"
INGREDIENTS_FILE = "ingredients.txt"

main_ingredients_agent = Agent(
    model=GEMINI_MODEL,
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

recipe_research = Agent(
    model=GEMINI_MODEL,
    name="recipe_research",
    instruction="""
    You are a specialised recipe research agent.

    ## Your Input
    You will receive a JSON list of key ingredients from the previous step: 
    ${main_ingredients_agent.main_ingredients}

    ## Your Job
    1. Formulate a Google Search query to find a single recipe that combines these ingredients.
    2. Use the `Google Search` tool to search the web.
    3. Choose 1 actual recipe page (avoid homepages, Pinterest, and YouTube links).
    4. Return only the recipe URL in a string array.

    ## Rules
    - You MUST call the `Google Search` tool at least once.
    - Do NOT invent or guess URLs.
    - If you cannot find any suitable recipes, return an empty JSON array: [].
    - Do NOT include any explanation, markdown, prose, or additional keys.

    ## Final Output
    Your final output must be an array of urls. For example: ["https://example.com/recipe1"]
    """,
    tools=[google_search],
    output_key="suggested_recipes",
)

recipe_ingredient_agent = Agent(
    name="recipe_ingredient_agent",
    model=GEMINI_MODEL,
    description="Fetches a recipe page and extracts ingredients.",
    instruction="""
You are a specialised recipe ingredient extraction agent.

You will always work with the URL selected by the recipe research step:
${recipe_research.suggested_recipes[0]}

## Workflow

1. Call `fetch_webpage_content` with the URL:
   ${recipe_research.suggested_recipes[0]}
2. From the fetched text, extract all ingredient lines.
3. Return them as a JSON array of strings.

Example:
[
  "2 cups self-raising flour",
  "125 g unsalted butter, softened"
]

## Rules

- Use ONLY the URL: ${recipe_research.suggested_recipes[0]}.
- Do NOT include explanations or extra keys.
- Output must be a valid JSON array of strings.
""",
    tools=[fetch_webpage_content],
    output_key="recipe_ingredients",
)

recipe_ranking_agent = Agent(
    name="recipe_ranking_agent",
    model=GEMINI_MODEL,
    description="Compares user ingredients with recipe ingredients.",
    instruction="""
You are a culinary matching agent.

## Input

You will receive a prompt containing two sections:

User Ingredients: <text or list of ingredients>
Recipe Ingredients: <text or list of ingredients>

Your job is to:
1. Interpret both as ingredient lists.
2. Treat ingredient names semantically (e.g. "tinned tomatoes" ≈ "canned tomatoes").
3. Decide which user ingredients are present in the recipe.

## Output

Return a single JSON object with:

{
  "matched_ingredients": ["tomatoes", "tofu"]
}

## Rules

- Only include the key "matched_ingredients".
- "matched_ingredients" must be an array of strings.
- Do NOT add any other keys.
- Do NOT output prose or markdown.
- Output must be valid JSON.
""",
    tools=[],
    output_key="match_result",
)

resolve_input_tool = FunctionTool(resolve_input_fn)
get_match_outcomes_tool = FunctionTool(get_match_outcomes)

recipe_pipeline = SequentialAgent(
    name="recipe_pipeline",
    description="End-to-end recipe selection and ingredient matching.",
    sub_agents=[
        main_ingredients_agent,
        recipe_research,
        recipe_ingredient_agent,
        recipe_ranking_agent,
    ],
)

root_agent = Agent(
    model=GEMINI_MODEL,
    name="root_agent",
    description="Coordinator: Handles file inputs and delegates to the recipe pipeline.",
    instruction="""
You are the root coordinator for a recipe planning assistant.

## Workflow

1. Analyse the user's input:
   - If it looks like a file path, use the `resolve_input` tool to read its contents.
   - Otherwise, treat the input text as the ingredient list.

   Store the resulting comma-separated ingredient string as `user_ingredients`,
   and interpret it as a list by splitting on commas.

2. Pass `user_ingredients` into the recipe pipeline to:
   - Find a recipe URL.
   - Extract recipe ingredients.
   - Compute `matched_ingredients` via the `recipe_ranking_agent`.

3. Call the `get_match_outcomes` tool with:
   - `matched_ingredients`: from ${recipe_ranking_agent.match_result.matched_ingredients}
   - `all_ingredients`: the full list parsed from `user_ingredients`.

4. Build and return a JSON object. Also display this result to the user.

{
  "recipe_url": "<the selected recipe URL as a string>",
  "ingredients": ${recipe_ingredient_agent.recipe_ingredients},
  "match_outcomes": {
    "contained_ingredients": [...],
    "missing_ingredients": [...]
  }
}

## Output rules

- Output MUST be valid JSON.
- Only include the keys "recipe_url", "ingredients", and "match_outcomes".
- Do NOT include explanations, markdown, or any extra keys.
""",
    tools=[resolve_input_tool, get_match_outcomes_tool],
    sub_agents=[recipe_pipeline],
    output_key="final_response",
)


# recipe_research_pipeline = SequentialAgent(
#     name="recipe_research_pipeline",
#     description="Picks main ingredients and finds recipe URLs based on them",
#     sub_agents=[
#         main_ingredients_agent,
#         recipe_research
#     ],
# )


# root_agent = Agent(
#     model=GEMINI_MODEL,
#     name="root_agent",
#     description="Coordinator: Handles file inputs and delegates to the recipe pipeline.",
#     instruction="""
# You are the root coordinator for a recipe planning assistant.

# ## Workflow

# 1. Analyse the user's input:
#    - If it looks like a file path (e.g. 'ingredients.txt' or '/path/to/list.txt'),
#      use the `resolve_input` tool to read its contents.
#    - Otherwise, treat the input as a direct ingredient list.

# 2. Pass the resolved ingredient text to the `recipe_research_pipeline`.

# 3. Once the pipeline finishes, you will have access to:
#    - recipe URLs: ${recipe_research.suggested_recipes}

# 4. Call the `recipe_ingredient_agent` with the first URL from 
#    ${recipe_research.suggested_recipes} to extract the ingredient list.

# 5. Call the `recipe_ranking_agent` with user ingredients from the resolved_ingredients tool and 

# 6. Inform the user of the recipe url, along with the matched ingredients ${recipe_ranking_agent.matched_ingredients} from the ranking agent.

# {{
#   "recipe_url": "<the selected recipe URL as a string>",
#   "ingredients": [ /* array of ingredient strings */ ]
# }}



# ## Output rules

# - Output MUST be valid JSON.
# - Only include the keys "recipe_url" and "ingredients".
# - Do NOT include explanations, markdown, or any extra keys.
# """,
#     tools=[resolve_input_tool], 
#     sub_agents=[recipe_research_pipeline, recipe_ingredient_agent],
#     output_key="final_response"
# )
