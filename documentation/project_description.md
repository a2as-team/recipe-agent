# Recipe Agent

## Problem Statement 

There are endless possibilities of recipes you can make, but you often might not have all the ingredients at hand. Cooking with what you already have helps reduce waste, and most cookbook recipes may not match all your ingredients. Researching recipes, checking ingredient lists, and finding compatible substitutes can also be time consuming. 

In your pantry say you have:
- Chicken
- Rice
- Black beans

What recipes can you make? And what additional ingredients do you need?

By identifying recipes that use the ingredients you already have, you can minimise extra trips to the shops!

The goal of this project is to automate that workflow:

	1.	Take a list of ingredients (from a file or prompt)

	2.	Find recipes that are built around those core ingredients
    
	3.	Clearly separate what you already have from what you’d need to buy

## Why agents? 

Large language models alone struggle with larger contexts and can confuse URLs and recipes and might make up fictional recipes.

As there are usually differences in user ingredients and recipe ingredients, language models provide an excellent solution for matching ingredients with different spellings, for example, they can match canned tomatoes and tinned tomatoes and other similar ingredients. Agents are also useful when tooling is used to improve consistency, leading to more deterministic outputs and can efficiently and intelligently integrate services such as Google search.

## What I created

![Architecture](architecture.png)

The agent workflow is broadly:

1.	Understanding and parsing the input file or prompt

2.	Extracting the key ingredients that should drive the search

3.	Searching the web for suitable recipes

4.	Filtering out invalid URLs

5.	Extracting structured ingredient lists from messy HTML

6.	Comparing recipe ingredients with the pantry list

7.	Presenting a friendly summary back to the user
å

This workflow is demonstrated in the architecture. The workflow calls these agents sequentially and the recipe research module has a feedback loop to validate urls through a critic agent.

## Demo 

`Find me a recipe using the following ingredients`
ingredients.txt

```text
chicken
beans
rice
```

![UI](demo/recipe_from_list.png)

## The Build

The agent pipeline uses `SequentialAgent` to run the agent pipeline. The agents call various helper tools outlined in blue in the agent architecture diagram. 
The recipe research pipeline uses `LoopAgent` to loop through a research_agent and a critic agent using the 'google_search' tool to find and validate recipes.
As these agents collectively gather information including the recipe source, ingredients and matching ingredients, this information from the model context is summarised through the `display agent`

### Agents

- `input_agent` – resolves file path vs free text
- `main_ingredients_agent` – extracts key ingredients from user text for search
- `recipe_search_agent` – finds recipe URLs via Google search based on key ingredients
- `url_critic_agent` – validates search agent URLs and can call `exit_loop`
- `recipe_verification_loop` – LoopAgent that iterates search and critiques search
- `recipe_ingredient_agent` – fetches the recipe page and extracts ingredients
- `recipe_ranking_agent` – compares user ingredients vs recipe ingredients 
- `display_agent`  - summarises the data as markdown output for the user

### Tools

- `resolve_input` – extracts user input when it is a file path
- `get_match_outcomes` – computes matched and missing ingredients by comparing sets
- `google_search` 
- `fetch_webpage_content` – fetches page HTML/text from a URL


## If I had more time, this is what I'd do

- Run pipeline in parallel to suggest and rank multiple recipes simultaneously, giving the user more choices.
- Store recipe text content in a model context to allow users to ask follow-up questions on the recipe.
- Deploy to API with JSON output for application integration, and make an engaging.
- Integrate agent with other services such as recipe RSS feeds, shopping applications, and shopping lists.
- Allow the user to save the recipe as a downloadable markdown file or automate recipe bookmarking

## Concepts Included

- Agent powered by an LLM
- Sequential agents
- Loop agents
- Model Context Protocol (MCP)
- custom tools
- built-in tools (Google Search)
- Agent to Agent Protocol (A2A).