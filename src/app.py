import os
import asyncio
from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from agent import recipe_agent

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise RuntimeError(
        "GOOGLE_API_KEY is not set. Add it to your .env before running the app."
    )
async def main():
    print("Recipe Assistant Initialised. Type 'exit' to quit.")
    runner = InMemoryRunner(agent=recipe_agent)


    chat_session = [] 

    while True:
        try:
            user_input = input("\nUser: ")
            if user_input.lower() in ['exit', 'quit']:
                break

            
            response = await runner.run_debug(user_input)
            
            print(f"\nAgent: {response.text}")

        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(main())
    main()
