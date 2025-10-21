# models.py
from django.db import models

class Recipe(models.Model):
    # Basic Info
    recipe_id = models.IntegerField(unique=True)
    title = models.CharField(max_length=255)
    image = models.URLField(blank=True, null=True)
    
    # Details
    ready_in_minutes = models.IntegerField(null=True, blank=True)
    servings = models.IntegerField(null=True, blank=True)
    source_url = models.URLField(blank=True, null=True)
    
    # Content
    summary = models.TextField(blank=True, null=True)
    instructions = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ['-created_at']


class Ingredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='ingredients')
    name = models.CharField(max_length=255)
    amount = models.CharField(max_length=100, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    original = models.CharField(max_length=500)
    
    def __str__(self):
        return f"{self.name} - {self.recipe.title}"


class RecipeTag(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='tags')
    tag_type = models.CharField(max_length=50)  # 'cuisine', 'diet', 'dish_type'
    value = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.tag_type}: {self.value}"
    
    class Meta:
        unique_together = ['recipe', 'tag_type', 'value']


# populate_recipes.py
import requests
import re
from django.db import transaction
from .models import Recipe, Ingredient, RecipeTag

def populate_recipes_from_api(api_key, query='', cuisine='', diet='', number=20):
    """
    Populate Django database with recipes from Spoonacular API
    
    Args:
        api_key (str): Your Spoonacular API key
        query (str): Search term (e.g., 'pasta', 'chicken')
        cuisine (str): Cuisine type (e.g., 'italian', 'mexican')
        diet (str): Diet type (e.g., 'vegetarian', 'vegan')
        number (int): Number of recipes to fetch (max 100)
    
    Returns:
        dict: Statistics about the import
    """
    base_url = "https://api.spoonacular.com/recipes/complexSearch"
    
    params = {
        'apiKey': api_key,
        'number': number,
        'addRecipeInformation': True,
        'fillIngredients': True
    }
    
    if query:
        params['query'] = query
    if cuisine:
        params['cuisine'] = cuisine
    if diet:
        params['diet'] = diet
    
    try:
        # Fetch recipes
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()
        recipes_data = data.get('results', [])
        
        stats = {
            'total_fetched': len(recipes_data),
            'created': 0,
            'updated': 0,
            'errors': 0
        }
        
        for recipe_data in recipes_data:
            try:
                with transaction.atomic():
                    # Create or update recipe
                    recipe, created = Recipe.objects.update_or_create(
                        recipe_id=recipe_data.get('id'),
                        defaults={
                            'title': recipe_data.get('title', ''),
                            'image': recipe_data.get('image', ''),
                            'ready_in_minutes': recipe_data.get('readyInMinutes'),
                            'servings': recipe_data.get('servings'),
                            'source_url': recipe_data.get('sourceUrl', ''),
                            'summary': clean_html(recipe_data.get('summary', '')),
                            'instructions': clean_html(recipe_data.get('instructions', '')),
                        }
                    )
                    
                    if created:
                        stats['created'] += 1
                    else:
                        stats['updated'] += 1
                    
                    # Clear existing ingredients and tags for updates
                    if not created:
                        recipe.ingredients.all().delete()
                        recipe.tags.all().delete()
                    
                    # Add ingredients
                    ingredients = recipe_data.get('extendedIngredients', [])
                    for ing in ingredients:
                        Ingredient.objects.create(
                            recipe=recipe,
                            name=ing.get('name', ''),
                            amount=str(ing.get('amount', '')),
                            unit=ing.get('unit', ''),
                            original=ing.get('original', '')
                        )
                    
                    # Add cuisines as tags
                    for cuisine in recipe_data.get('cuisines', []):
                        RecipeTag.objects.create(
                            recipe=recipe,
                            tag_type='cuisine',
                            value=cuisine.lower()
                        )
                    
                    # Add diets as tags
                    for diet in recipe_data.get('diets', []):
                        RecipeTag.objects.create(
                            recipe=recipe,
                            tag_type='diet',
                            value=diet.lower()
                        )
                    
                    # Add dish types as tags
                    for dish_type in recipe_data.get('dishTypes', []):
                        RecipeTag.objects.create(
                            recipe=recipe,
                            tag_type='dish_type',
                            value=dish_type.lower()
                        )
                    
                    print(f"✓ {'Created' if created else 'Updated'}: {recipe.title}")
                    
            except Exception as e:
                stats['errors'] += 1
                print(f"❌ Error processing recipe: {e}")
        
        return stats
        
    except requests.exceptions.RequestException as e:
        print(f"❌ API Error: {e}")
        return {'error': str(e)}


def clean_html(text):
    """Remove HTML tags from text"""
    if not text:
        return ''
    return re.sub('<.*?>', '', text)


def populate_by_ingredients(api_key, ingredients, number=20):
    """
    Populate recipes based on available ingredients
    
    Args:
        api_key (str): Your Spoonacular API key
        ingredients (str or list): Ingredients (e.g., 'chicken,rice' or ['chicken', 'rice'])
        number (int): Number of recipes to fetch
    
    Returns:
        dict: Statistics about the import
    """
    if isinstance(ingredients, list):
        ingredients = ','.join(ingredients)
    
    base_url = "https://api.spoonacular.com/recipes/findByIngredients"
    
    params = {
        'apiKey': api_key,
        'ingredients': ingredients,
        'number': number,
        'ranking': 2
    }
    
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        recipes_data = response.json()
        
        stats = {
            'total_fetched': len(recipes_data),
            'created': 0,
            'updated': 0,
            'errors': 0
        }
        
        # Get detailed info for each recipe
        for recipe_summary in recipes_data:
            recipe_id = recipe_summary.get('id')
            
            # Fetch full recipe details
            detail_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
            detail_params = {'apiKey': api_key}
            
            try:
                detail_response = requests.get(detail_url, params=detail_params)
                detail_response.raise_for_status()
                recipe_data = detail_response.json()
                
                with transaction.atomic():
                    recipe, created = Recipe.objects.update_or_create(
                        recipe_id=recipe_data.get('id'),
                        defaults={
                            'title': recipe_data.get('title', ''),
                            'image': recipe_data.get('image', ''),
                            'ready_in_minutes': recipe_data.get('readyInMinutes'),
                            'servings': recipe_data.get('servings'),
                            'source_url': recipe_data.get('sourceUrl', ''),
                            'summary': clean_html(recipe_data.get('summary', '')),
                            'instructions': clean_html(recipe_data.get('instructions', '')),
                        }
                    )
                    
                    if created:
                        stats['created'] += 1
                    else:
                        stats['updated'] += 1
                    
                    # Clear existing data
                    if not created:
                        recipe.ingredients.all().delete()
                        recipe.tags.all().delete()
                    
                    # Add ingredients
                    for ing in recipe_data.get('extendedIngredients', []):
                        Ingredient.objects.create(
                            recipe=recipe,
                            name=ing.get('name', ''),
                            amount=str(ing.get('amount', '')),
                            unit=ing.get('unit', ''),
                            original=ing.get('original', '')
                        )
                    
                    print(f"✓ {'Created' if created else 'Updated'}: {recipe.title}")
                    
            except Exception as e:
                stats['errors'] += 1
                print(f"❌ Error processing recipe {recipe_id}: {e}")
        
        return stats
        
    except requests.exceptions.RequestException as e:
        print(f"❌ API Error: {e}")
        return {'error': str(e)}


# Example usage in Django shell or management command:
"""
from your_app.populate_recipes import populate_recipes_from_api, populate_by_ingredients

# Example 1: Populate with pasta recipes
stats = populate_recipes_from_api(
    api_key='YOUR_API_KEY',
    query='pasta',
    number=20
)
print(stats)

# Example 2: Populate with Italian recipes
stats = populate_recipes_from_api(
    api_key='YOUR_API_KEY',
    cuisine='italian',
    number=30
)

# Example 3: Populate with vegetarian recipes
stats = populate_recipes_from_api(
    api_key='YOUR_API_KEY',
    diet='vegetarian',
    number=25
)

# Example 4: Populate based on ingredients
stats = populate_by_ingredients(
    api_key='YOUR_API_KEY',
    ingredients='chicken,rice,tomato',
    number=15
)

# Example 5: Combine filters
stats = populate_recipes_from_api(
    api_key='YOUR_API_KEY',
    query='chicken',
    cuisine='asian',
    number=20
)
"""