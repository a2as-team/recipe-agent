from pathlib import Path
from typing import Dict, List, Any
import requests
from bs4 import BeautifulSoup

# def load_ingredients(path: str = "src/ingredients.txt") -> List[str]:
#     """Reads the user's pantry from a text file."""
#     file_path = Path(path)
#     if not file_path.exists():
#         return ["Salt", "Pepper"] # Default fallback
        
#     raw_text = file_path.read_text(encoding="utf-8")
#     return [line.strip() for line in raw_text.splitlines() 
#             if line.strip() and not line.strip().startswith("#")]

def load_ingredients(path: str | Path) -> List[str]:
    """
    Return a simple list of ingredients from the file.

    Args:
        path: path to ingredients.txt

    Returns:
        list[str] of ingredients (stripped, no comments)
    """
    ingredients_path = Path(path)

    if not ingredients_path.exists():
        return []

    raw_text = ingredients_path.read_text(encoding="utf-8")

    items: List[str] = [
        line.strip()
        for line in raw_text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    return items


def match_recipe_ingredients(
    recipe_ingredients: List[str],
    pantry_ingredients: List[str]
) -> Dict[str, Any]:
    """
    Compare recipe ingredients with pantry ingredients.

    Args:
        recipe_ingredients: list of required ingredients
        pantry_ingredients: list of available ingredients

    Returns only:
        - score (0..1)
        - have
        - missing
    """

    recipe_set = {s.lower().strip() for s in recipe_ingredients if s.strip()}
    pantry_set = {s.lower().strip() for s in pantry_ingredients if s.strip()}

    if not recipe_set:
        return {
            "score": 1.0,
            "have": [],
            "missing": []
        }

    have = sorted(recipe_set.intersection(pantry_set))
    missing = sorted(recipe_set.difference(pantry_set))

    score = len(have) / len(recipe_set)

    return {
        "score": score,
        "have": have,
        "missing": missing
    }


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
        return text[:10000] # Truncate if too long for the context window
    except Exception as e:
        return f"Error reading website: {e}"
    
if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent.parent
    INGREDIENTS_FILE = BASE_DIR/"src"/"ingredients.txt"

    print("Debug info ")
    print(f"Base dir: {BASE_DIR}")
    print(f"Using:    {INGREDIENTS_FILE}\n")

    print("load_ingredients() ")
    pantry_list = load_ingredients(INGREDIENTS_FILE)
    print(pantry_list, "\n")

    print("match_recipe_ingredients() ")
    example_recipe = [
        "chicken thighs",
        "garlic",
        "onion",
        "olive oil",
        "lemon",
        "paprika",
    ]

    result = match_recipe_ingredients(example_recipe, pantry_list)
    for key, value in result.items():
        print(f"{key}: {value}")


    print("\n fetch_webpage_content()")
    url = "https://blueprint.bryanjohnson.com/blogs/recipes/grain-free-porridge-with-butterfly-pea-flower"

    page_text = fetch_webpage_content(url)
    print(f"Fetched {len(page_text)} characters of page text.")
    print("text", page_text[:500], "...\n")