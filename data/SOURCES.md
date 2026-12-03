# IndianFoodAI - Dataset Sources

## 1. USDA FoodData Central
Purpose: Basic food ingredients and nutrient information.
License: CC0 1.0
Website: https://fdc.nal.usda.gov/

## 2. Katori Indian Food Dataset
Purpose: Indian cooked dishes and recipe-based nutrition estimates.
License: CC BY 4.0
Website: https://getkatori.com/data

## 3. Indian Food Composition Tables 2017
Publisher: ICMR - National Institute of Nutrition.
Purpose: Indian food composition reference.
Website: https://www.nin.res.in/ebooks/IFCT2017.pdf
Status: Do not redistribute extracted electronic data
without required written permission.

## 4. Indian Nutrient Databank
Purpose: Reference for Indian recipes.
Website: https://www.anuvaad.org.in/indian-nutrient-databank/
Status: Check dataset redistribution permissions.

## Data Quality Rules
- Store nutrition values per 100 grams.
- Record the source for every food.
- Keep unknown nutrient values as NULL.
- Never invent missing nutritional values.
- Distinguish raw ingredients from cooked recipes.
- Label recipe-based values as estimates.