from pathlib import Path
from typing import Dict, List, Any
from google.genai import types
import requests
import os
from bs4 import BeautifulSoup

retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)

def resolve_input_fn(user_input: str) -> str:
    """
    Checks if the input is a file path. If yes, reads the file and returns
    a comma-separated ingredient list. Otherwise returns the raw user input.
    """
    if os.path.isfile(user_input):
        try:
            with open(user_input, "r", encoding="utf-8") as file_obj:
                ingredients = [
                    line.strip()
                    for line in file_obj.readlines()
                    if line.strip() and not line.strip().startswith("#")
                ]

            if not ingredients:
                return ""

            # Just a clean list: "tomatoes, tofu, salt"
            return ", ".join(ingredients)

        except OSError as exc:
            # Bubble the error as text; your agent can surface it if needed
            return f"ERROR: Could not read ingredients file: {exc}"

    # Not a file, treat as already an ingredient description
    return user_input


def fetch_webpage_content(url: str) -> str:
    """
    Fetches the text content from a URL for the agent to read.
    """
    try:
        # Use a real user-agent to avoid being blocked by recipe sites
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Get text and clean it up to save token usage
        text = soup.get_text(separator=' ', strip=True)
        res = text[:10000] # Truncate if too long for the context window
        return res
    except Exception as e:
        return f"Error reading website: {e}"
    
if __name__ == "__main__":

    INGREDIENTS_FILE = Path(__file__).resolve().parent/"ingredients.txt"
    print("resolve_input_fn() ")
    result1 = resolve_input_fn(INGREDIENTS_FILE)
    print(result1, "\n")

    result2 = resolve_input_fn("Find chicken and rice recipes")
    print(result2, "\n")

    print("\n fetch_webpage_content()")
    url = "https://blueprint.bryanjohnson.com/blogs/recipes/grain-free-porridge-with-butterfly-pea-flower"

    page_text = fetch_webpage_content(url)
    print(f"Fetched {len(page_text)} characters of page text.")
    # print("text", page_text[:500], "...\n")

def get_match_outcomes(
    matched_ingredients: List[str],
    all_ingredients: List[str],
) -> Dict[str, Any]:
    """
    Given matched ingredients and the full list of user ingredients,
    return which are contained and which are missing.
    """
    matched_norm = {m.strip().lower() for m in matched_ingredients}

    contained: List[str] = []
    missing: List[str] = []

    for ing in all_ingredients:
        norm = ing.strip().lower()
        if norm in matched_norm:
            contained.append(ing)
        else:
            missing.append(ing)

    return {
        "contained_ingredients": contained,
        "missing_ingredients": missing,
    }



# def resolve_input(user_input: str) -> str:
#     """
#     Checks if the input is a file path. If yes, reads the file and formats the
#     ingredients for the researcher agent. Otherwise returns the raw user input.
#     """

#     if os.path.isfile(user_input):
#         try:
#             with open(user_input, "r", encoding="utf-8") as file_obj:
#                 ingredients = [
#                     line.strip() for line in file_obj.readlines() if line.strip()
#                 ]

#             ingredients_str = ", ".join(ingredients)
#             return f"Find a recipe that uses the following ingredients: {ingredients_str}"
#         except OSError as exc:
#             return f"Error reading file: {exc}"

#     return user_input


# def match_recipe_ingredients(
#     recipe_ingredients: List[str],
#     pantry_ingredients: List[str]
# ) -> Dict[str, Any]:
#     """
#     Compare recipe ingredients with pantry ingredients.

#     Args:
#         recipe_ingredients: list of required ingredients
#         pantry_ingredients: list of available ingredients

#     Returns only:
#         - score (0..1)
#         - have
#         - missing
#     """

#     recipe_set = {s.lower().strip() for s in recipe_ingredients if s.strip()}
#     pantry_set = {s.lower().strip() for s in pantry_ingredients if s.strip()}

#     if not recipe_set:
#         return {
#             "score": 1.0,
#             "have": [],
#             "missing": []
#         }

#     have = sorted(recipe_set.intersection(pantry_set))
#     missing = sorted(recipe_set.difference(pantry_set))

#     score = len(have) / len(recipe_set)

#     return {
#         "score": score,
#         "have": have,
#         "missing": missing
#     }



    
# if __name__ == "__main__":
#     BASE_DIR = Path(__file__).resolve().parent.parent
#     INGREDIENTS_FILE = BASE_DIR/"src"/"ingredients.txt"

#     print("Debug info ")
#     print(f"Base dir: {BASE_DIR}")
#     print(f"Using:    {INGREDIENTS_FILE}\n")

#     print("load_ingredients() ")
#     pantry_list = load_ingredients(INGREDIENTS_FILE)
#     print(pantry_list, "\n")

#     print("match_recipe_ingredients() ")
#     example_recipe = [
#         "chicken thighs",
#         "garlic",
#         "onion",
#         "olive oil",
#         "lemon",
#         "paprika",
#     ]

#     result = match_recipe_ingredients(example_recipe, pantry_list)
#     for key, value in result.items():
#         print(f"{key}: {value}")






# def load_ingredients(path: str | Path) -> List[str]:
#     """
#     Return a simple list of ingredients from the file.

#     Args:
#         path: path to ingredients.txt

#     Returns:
#         list[str] of ingredients (stripped, no comments)
#     """
#     ingredients_path = Path(path)

#     if not ingredients_path.exists():
#         return []

#     raw_text = ingredients_path.read_text(encoding="utf-8")

#     items: List[str] = [
#         line.strip()
#         for line in raw_text.splitlines()
#         if line.strip() and not line.strip().startswith("#")
#     ]

#     return items