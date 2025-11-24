import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner

from app.agent import root_agent
from app.tools import resolve_input

load_dotenv()


def _require_api_key() -> None:
    """Ensure GOOGLE_API_KEY is available before running any agents."""
    if not os.getenv("GOOGLE_API_KEY"):
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Add it to your environment or .env file."
        )


async def main() -> None:
    _require_api_key()

    ingredients_path = Path("app/ingredients.txt")
    if not ingredients_path.exists():
        print(f"Error: The file '{ingredients_path}' was not found.")
        return

    user_message = resolve_input(str(ingredients_path))
    print(f"\n>>> User message to root agent:\n{user_message}\n")

    runner = InMemoryRunner(agent=root_agent)
    response = await runner.run_debug(user_message)

    print("\n=== Final Output ===\n")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())
