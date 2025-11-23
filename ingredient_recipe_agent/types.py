from typing import Optional, Union

from google.genai import types
from pydantic import BaseModel, Field

class Ingredients(BaseModel):
    """A list of ingredients."""
    ingredients: list[str]

class RecipeURLs(BaseModel):
    """A list of recipe urls."""
    urls: list[str]
