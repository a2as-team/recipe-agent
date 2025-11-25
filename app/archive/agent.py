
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

# root_agent = Agent(
#     model=GEMINI_FLASH,
#     name="root_agent",
#     description="Coordinator: Handles file inputs and delegates to the recipe pipeline.",
#     instruction="""
# You are the root coordinator for a recipe planning assistant.

# ## Workflow

# 1. Analyse the user's input:
#    - If it looks like a file path, use the `resolve_input` tool to read its contents.
#    - Otherwise, treat the input text as the ingredient list.

#    Store the resulting comma-separated ingredient string as `user_ingredients`,
#    and interpret it as a list by splitting on commas.

# 2. Pass `user_ingredients` into the recipe pipeline to:
#    - Find a recipe URL.
#    - Extract recipe ingredients.
#    - Compute `matched_ingredients` via the `recipe_ranking_agent`.

# 3. Call the `get_match_outcomes` tool with:
#    - `matched_ingredients`: from ${recipe_ranking_agent.match_result.matched_ingredients}
#    - `all_ingredients`: the full list parsed from `user_ingredients`.

# 4. Build and return a JSON object

# {
#   "recipe_url": "<the selected recipe URL as a string>",
#   "ingredients": ${recipe_ingredient_agent.recipe_ingredients},
#   "match_outcomes": {
#     "contained_ingredients": [...],
#     "missing_ingredients": [...]
#   }
# }

# 5. Print this json result formatted for user and then return the object

# ## Output rules

# - Output MUST be valid JSON.
# - Only include the keys "recipe_url", "ingredients", and "match_outcomes".
# - Do NOT include explanations, markdown, or any extra keys.
# """,
#     tools=[resolve_input_tool, get_match_outcomes_tool],
#     sub_agents=[recipe_pipeline],
#     output_key="final_response",
# )


# recipe_pipeline = SequentialAgent(
#     name="recipe_pipeline",
#     description="End-to-end recipe selection and ingredient matching.",
#     sub_agents=[
#         main_ingredients_agent,
#         recipe_research,
#         recipe_ingredient_agent,
#         recipe_ranking_agent,
#     ],
# )

# resolve_input_tool = FunctionTool(resolve_input)
# get_match_outcomes_tool = FunctionTool(get_match_outcomes)

# root_agent = Agent(
#     model=GEMINI_FLASH,
#     name="root_agent",
#     description="Coordinator: aggregates pipeline outputs and presents the result.",
#     instruction="""
# You are the root coordinator for a recipe planning assistant.

# Treat these templated values as ground truth. Do NOT try to rerun these agents.

# 1. Start from the user's original input text.
# 2. If the input appears to be a file path, you MAY call the `resolve_input` tool
#    to read its contents and then use that text instead.
# 3. Take the final ingredient text and:
#    - Split on commas (",") to obtain a list of ingredient strings.
#    - Trim whitespace from each ingredient.
#    - Call this list `all_ingredients`.

# 4. Pass this input into the `recipe_pipeline` and run.

# 5. Call the `get_match_outcomes` tool with inputs:
#     - `matched_ingredients`: from ${recipe_ranking_agent.matched_ingredients}
#     - `all_ingredients`: the full list parsed from `user_ingredients`.

# 5. Display the following information from the recipe_pipeline

# - "Recipe URL": ${recipe_research.suggested_recipe_url}.

# - "Recipe Ingredients":
#   - Set this to ${recipe_ingredient_agent.recipe_ingredients}
#     (the full list of ingredient strings from the recipe page).

# - "Details":
#   - "contained_ingredients": value from the `get_match_outcomes` tool output.
#   - "missing_ingredients": value from the `get_match_outcomes` tool output.


# """,
#     tools=[resolve_input_tool, get_match_outcomes_tool],
#     # Keeping recipe_pipeline here is harmless; it just declares relationship.
#     sub_agents=[recipe_pipeline],
#     output_key="final_response",
# )