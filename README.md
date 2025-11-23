# Pantry Recipe Agent

Google ADK agent that suggests recipes from the pantry list in `files/ingredients.txt`.

## Setup

- Create and activate a virtual environment and install dependencies
  `python3 -m venv .venv`
  `source .venv/bin/activate`
  `pip install -r requirements.txt`

- Configure your API key in `.env` (use the provided placeholder):  
  `GOOGLE_API_KEY="your-key"`

[Docs reference](https://google.github.io/adk-docs/get-started/python/)

## Run agent

adk run src

src/

adk web --port 8000

## TODO

- [ ] Suggest recipes with desired ingredient
- [x] Retreive recipes ingredients from recipe URL
- [x] Suggest recipe URLs based on ingredient match (deterministic)

## Features

### recipe_research_agent

- Import pantry list
- Specify ingredients in prompt
  
### recipe_ingredient_agent

### ingredient_match_agent

## Pipeline

recipe_research_agent (n = 5) -> recipe_ingredient_agent -> ingredient_match_agent -> rank top 3