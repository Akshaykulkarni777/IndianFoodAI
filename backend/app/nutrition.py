
from sqlalchemy import func
from .models import Food

FIELDS = [
    ("calories", "Calories", "kcal"),
    ("protein", "Protein", "g"),
    ("carbohydrates", "Carbohydrates", "g"),
    ("fat", "Total fat", "g"),
    ("fibre", "Dietary fibre", "g"),
    ("sugar", "Sugar", "g"),
    ("saturated_fat", "Saturated fat", "g"),
    ("sodium", "Sodium", "mg"),
    ("calcium", "Calcium", "mg"),
    ("iron", "Iron", "mg"),
    ("potassium", "Potassium", "mg"),
    ("vitamin_c", "Vitamin C", "mg")
]

PREPARATION_ORDER = {
    "standard": 0,
    "home": 1,
    "restaurant": 2,
    "dhaba": 3
}


def find_food(db, name, preparation=None):
    name = " ".join(name.strip().split())

    query = db.query(Food).filter(
        func.lower(Food.name) == name.lower()
    )

    if preparation:
        query = query.filter(
            func.lower(Food.preparation) == preparation.lower()
        )

    exact_matches = query.all()

    if exact_matches:
        return min(
            exact_matches,
            key=lambda f: PREPARATION_ORDER.get(
                f.preparation, 99
            )
        )

    words = [w.lower() for w in name.split() if len(w) > 2]

    query = db.query(Food)

    if preparation:
        query = query.filter(
            func.lower(Food.preparation) == preparation.lower()
        )

    foods = query.all()

    scored = [
        (
            sum(w in f.name.lower() for w in words)
            / max(len(words), 1),
            PREPARATION_ORDER.get(f.preparation, 99),
            f
        )
        for f in foods
    ]

    scored.sort(key=lambda x: (-x[0], x[1]))

    return scored[0][2] if scored and scored[0][0] > 0 else None


def calculate(food, grams):
    ratio = grams / 100

    values = {
        key: (
            round(float(getattr(food, key)) * ratio, 2)
            if getattr(food, key) is not None
            else None
        )
        for key, _, _ in FIELDS
    }

    return {
        "food_name": food.name,
        "preparation": food.preparation,
        "category": food.category,
        "serving_grams": round(grams, 1),
        "nutrients": values,
        "nutrient_labels": [
            {
                "key": key,
                "label": label,
                "unit": unit,
                "value": values[key]
            }
            for key, label, unit in FIELDS
        ],
        "source": food.source,
        "source_url": food.source_url,
        "confidence": food.confidence,
        "match_type": "database",
        "notice": (
            "Values are scaled from the stored per-100 g record. "
            "Unavailable nutrient values are shown as unknown. "
            "Recipes and preparation methods change actual values."
        )
    }
