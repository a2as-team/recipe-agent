import os
import asyncio  
from google.adk.runners import InMemoryRunner
from ingredient_recipe_agent.tools import resolve_input
from ingredient_recipe_agent.agent import root_agent
from dotenv import load_dotenv
load_dotenv() 

# Check if key is loaded (Optional debugging step)
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError

async def main():  
    INGREDIENTS_FILE = "ingredients.txt"

    
    if not os.path.exists(INGREDIENTS_FILE):
        print(f"Error: The file '{INGREDIENTS_FILE}' was not found.")
        return

    
    user_message = resolve_input(INGREDIENTS_FILE)

    print(f"\n>>> User message to root agent:\n{user_message}\n")

    runner = InMemoryRunner(agent=root_agent)

    
    
    response = await runner.run_debug(user_message)

    print("\n=== Final Output ===\n")
    print(response)

if __name__ == "__main__":
    asyncio.run(main())