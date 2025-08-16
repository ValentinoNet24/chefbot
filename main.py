# backend/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import openai

# === CONFIG ===
openai.api_key = "YOUR_OPENAI_API_KEY"  # <-- Replace with your OpenAI key

app = FastAPI(title="SmartChef AI Cookbook API")

# === REQUEST MODELS ===
class RecipeRequest(BaseModel):
    ingredients: str
    dietary_restrictions: str = ""
    cuisine_type: str = "any"
    skill_level: str = "beginner"
    time_available_minutes: int = 30

class MealPlannerRequest(BaseModel):
    dietary_preferences: str = ""
    meals_per_day: int = 3
    total_days: int = 3
    time_limit_minutes: int = 30

class ShoppingListRequest(BaseModel):
    recipe_text: str

# === RECIPE GENERATOR ===
@app.post("/generate_recipe")
async def generate_recipe(request: RecipeRequest):
    prompt = f"""
    You are a professional chef and recipe developer.
    Create a clear, easy-to-follow recipe based on the user's input.

    INPUT:
    - Ingredients: {request.ingredients}
    - Dietary Restrictions: {request.dietary_restrictions}
    - Cuisine Preference: {request.cuisine_type}
    - Cooking Skill Level: {request.skill_level}
    - Time Available: {request.time_available_minutes} minutes

    OUTPUT FORMAT:
    1. Recipe Title
    2. Short description (2-3 sentences)
    3. Prep Time / Cook Time / Total Time
    4. Ingredients list with amounts (include substitutions if needed)
    5. Step-by-step instructions (numbered; 1-2 sentences each)
    6. Nutritional info (calories, protein, carbs, fats per serving)
    7. Serving suggestions
    """
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful AI chef."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=700
        )
        recipe_text = response['choices'][0]['message']['content']
        return {"recipe": recipe_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# === SHOPPING LIST GENERATOR ===
@app.post("/shopping_list")
async def shopping_list(request: ShoppingListRequest):
    prompt = f"""
    Extract a clean shopping list from the following recipe.
    List only ingredients and quantities, one per line.

    RECIPE:
    {request.recipe_text}
    """
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful cooking assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=300
        )
        shopping_list_text = response['choices'][0]['message']['content']
        return {"shopping_list": shopping_list_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# === SIMPLE MEAL PLANNER ===
@app.post("/meal_plan")
async def meal_plan(request: MealPlannerRequest):
    prompt = f"""
    You are a meal planning assistant.
    Generate a {request.total_days}-day meal plan with {request.meals_per_day} meals per day.
    Dietary preferences: {request.dietary_preferences}
    Max cooking time per meal: {request.time_limit_minutes} minutes

    OUTPUT FORMAT:
    Day 1:
      Breakfast: Recipe title - 1 sentence description
      Lunch: Recipe title - 1 sentence description
      Dinner: Recipe title - 1 sentence description
    Day 2:
      ...
    """
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful cooking assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=700
        )
        meal_plan_text = response['choices'][0]['message']['content']
        return {"meal_plan": meal_plan_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# === HEALTH CHECK ===
@app.get("/")
async def root():
    return {"message": "SmartChef API is running!"}
