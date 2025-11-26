
from google.adk.tools.tool_context import ToolContext
from google.adk.tools.google_search_tool import google_search
from google.adk.agents import Agent, LoopAgent
from google.adk.tools import FunctionTool
try:  
    from app.tools import (
        fetch_webpage_content,
    )
except ModuleNotFoundError:
    from tools import (
        fetch_webpage_content,
    )

GEMINI_FLASH = "gemini-2.5-flash"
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
