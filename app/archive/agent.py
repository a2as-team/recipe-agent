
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
