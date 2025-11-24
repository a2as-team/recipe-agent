# Recipe Agent

Agent that suggests recipes from the pantry list from  a specified file such as `files/ingredients.txt` or a specified ingredients such as `find me chicken and rice recipes`

## Features

- Import pantry list or specify ingredients in prompt
- Searches recipes on google
- Extracts ingredients from recipe website
- Calculates matching and missing ingredients
- Summarises agent pipeline

## Architecture

![Architecture](images/architecture.png)

### Agents

- root_agent
-	main_ingredients_agent
-	recipe_research
-	recipe_ingredient_agent
-	recipe_ranking_agent

### Tools

-	resolve_input
-	get_match_outcomes
-	google_search
-	fetch_webpage_content

## Example

![Architecture](images/ui.png)

## Resources

[Project Link](https://www.kaggle.com/competitions/agents-intensive-capstone-project/overview)

[Docs reference](https://google.github.io/adk-docs/get-started/python/)

## Setup

Create and activate a virtual environment
`python -m venv .venv && source .venv/bin/activate` # On Windows: .venv\Scripts\activate

Install dependencies
`pip install -r requirements.txt`

- Configure your API key in `.env` (use the provided placeholder):  
  `GOOGLE_API_KEY="your-key"`

## Run agent

Refer to `makefile` to automate commands

Locally 
`adk run app`

In web ui
`adk web --port 8000`

