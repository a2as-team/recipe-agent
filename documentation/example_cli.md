# Example

Running agent `root_agent`, type `exit` to exit.

**[user]**: find me chicken and rice recipe  
**[main_ingredients_agent]**

```json
[
  "chicken",
  "rice"
]
```

**[recipe_research]**  
https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGua-VBbqSCJQB0wBjHxhAiGNvj_mGg3KYRLCAh_E-Qh1gUChYcAq_McXLZelGf4c4y_Y99lJTYT80sXyqwuDsmcylqnaNx6o3NSGJJ5qix3WZH4F4aP-JMfwwXKzHNiJtM68fdz3-Ch5J_YyUIWgZdR0t5oIc9Jg6enAicl5GLtw==

**[recipe_ingredient_agent]**

```json
[
  "6 cups water",
  "1 teaspoon kosher salt",
  "1 pound frozen boneless, skinless chicken tenders",
  "3 celery ribs, roughly chopped",
  "1 medium yellow onion, chopped (about 1 cup)",
  "1 1/2 cups long-grain white rice (the traditional is Carolina Gold, but any long-grain white rice will work)",
  "1 (10.5-ounce) can condensed cream of chicken soup",
  "Freshly ground black pepper, optional"
]
```

**[recipe_ranking_agent]**

```json
{
  "matched_ingredients": [
    "chicken",
    "rice"
  ]
}
```

---

**[user]**: find me a recipe with the following ingredients: `app/ingredients.txt`  
**[main_ingredients_agent]**

```json
[
  "chicken",
  "rice",
  "tinned tomatoes"
]
```

**[recipe_research]**  
https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHTH6CbB-d_PIG2EoPnnq0Ks1VjgvBBfY8DGR4K56aObqLwjm_6g4hizIWmMj6Yry-Z4Rpw8JMj0AMUfEr81ZwaMXWS0aEK7nspcN2WD3S9GFA0hRro0saH1M4ryJeMUg-ln2pFc96AC8tRdgXZd7d3NT6j4pNhS2xYI_niqQ==

**[recipe_ingredient_agent]**

```json
[
  "2-3 pounds of bone-in chicken thighs - about 6-8 thighs",
  "1 Tablespoon Montreal Chicken Spice (or any grill seasoning)",
  "Salt & Pepper",
  "1 1/2 cups white rice",
  "1 cup onion, chopped",
  "4 cloves minced garlic",
  "1 - 14.5 oz can of diced tomatoes, drained",
  "2 Tablespoons Tomato Boullion powder",
  "1 teaspoon Paprika",
  "3 cups water",
  "Optional: parsley to garnish"
]
```

**[recipe_ranking_agent]**

```json
{
  "matched_ingredients": [
    "rice",
    "chicken",
    "onions",
    "garlic",
    "tinned tomatoes"
  ]
}
```
