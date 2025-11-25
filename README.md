# Recipe Agent

Agent that suggests recipes from the pantry list from  a specified file such as `files/ingredients.txt` or a specified ingredients such as `find me chicken and rice recipes`

[Project Description](documentation/project_description.md)

## Features

- Import pantry list or specify ingredients in prompt
- Searches recipes on google
- Extracts ingredients from recipe website
- Calculates matching and missing ingredients

## Architecture

![Architecture](documentation/architecture.png)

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

## Examples

[See Examples Here](documentation/example.md)

[Example Ingredient lists](documentation/demo/ingredients_list.txt)

### Video demo

<video width="640" height="480" controls>
  <source src="documentation/demo/" type="video/mp4">
  Your browser does not support the video tag.
</video>

## Setup

Create and activate a virtual environment
`python -m venv .venv && source .venv/bin/activate` # On Windows: .venv\Scripts\activate

Install dependencies
`pip install -r requirements.txt`

Configure API key

[You can manage your API key on google cloud studio here](https://console.cloud.google.com/apis/credentials)

`echo "GOOGLE_GENAI_USE_VERTEXAI=True" >> app/.env`
`echo "GOOGLE_API_KEY=YOUR_AI_STUDIO_API_KEY" >> app/.env`

- Configure your API key in `.env` (use the provided placeholder):  
  `GOOGLE_API_KEY="your-key"`

## Run agent

Refer to `makefile` to automate commands

Locally 
`adk run app`

In web ui
`adk web --port 8000`

## Further Resources

[Project Link](https://www.kaggle.com/competitions/agents-intensive-capstone-project/overview)

[Docs reference](https://google.github.io/adk-docs/get-started/python/)

