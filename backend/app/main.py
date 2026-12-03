
import os
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from sqlalchemy.orm import Session
from sqlalchemy import desc

from dotenv import load_dotenv

from .database import Base, engine, get_db, SessionLocal
from .models import Food, MealLog
from .seed import seed_foods
from .nutrition import find_food, calculate
from . import ai_service


ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env")

UPLOADS = ROOT / "uploads"
UPLOADS.mkdir(exist_ok=True)


app = FastAPI(
    title="IndianFood AI",
    version="1.3",
    description="Indian food nutrition analysis with preparation-based records and daily tracking."
)


# --------------------------------------------------
# DATABASE STARTUP
# --------------------------------------------------

@app.on_event("startup")
def startup():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        seed_foods(db)

    finally:
        db.close()


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/api/health")
def health():

    return {
        "status": "ok",
        "photo_ai_enabled": ai_service.enabled()
    }


# --------------------------------------------------
# FOOD SEARCH
# --------------------------------------------------

@app.get("/api/foods")
def foods(q: str = "", db: Session = Depends(get_db)):

    search = q.strip()

    if len(search) > 100:
        raise HTTPException(
            400,
            "Search query is too long."
        )

    query = db.query(Food)

    if search:
        query = query.filter(
            Food.name.ilike(f"%{search}%")
        )

    records = query.order_by(
        Food.name,
        Food.preparation
    ).limit(500).all()

    preparation_order = [
        "home",
        "restaurant",
        "dhaba",
        "standard"
    ]

    grouped = {}

    for food in records:

        key = food.name.casefold()

        if key not in grouped:

            grouped[key] = {
                "id": food.id,
                "name": food.name,
                "category": food.category,
                "source": food.source,
                "preparations": []
            }

        if food.preparation not in grouped[key]["preparations"]:

            grouped[key]["preparations"].append(
                food.preparation
            )

    results = []

    for item in grouped.values():

        available = item["preparations"]

        preferred = next(
            (
                p for p in preparation_order
                if p in available
            ),
            available[0] if available else "standard"
        )

        results.append({
            "id": item["id"],
            "name": item["name"],
            "category": item["category"],
            "source": item["source"],
            "preparation": preferred,
            "preparations": available
        })

    return results[:50]


# --------------------------------------------------
# TEXT FOOD ANALYSIS
# --------------------------------------------------

@app.post("/api/analyze/text")
def analyze_text(
    payload: dict,
    db: Session = Depends(get_db)
):

    name = str(
        payload.get("food_name", "")
    ).strip()

    preparation = payload.get("preparation")

    if preparation is not None:

        preparation = str(
            preparation
        ).strip().lower()

        allowed = {
            "standard",
            "home",
            "restaurant",
            "dhaba"
        }

        if preparation not in allowed:
            raise HTTPException(
                400,
                "Invalid preparation type."
            )

    try:
        grams = float(
            payload.get("serving_grams", 100)
        )

    except (ValueError, TypeError):
        raise HTTPException(
            400,
            "Enter a valid serving size."
        )

    if not name or len(name) > 180:
        raise HTTPException(
            400,
            "Enter a valid food name."
        )

    if not 0 < grams <= 5000:
        raise HTTPException(
            400,
            "Serving size must be between 1 and 5000 grams."
        )

    food = find_food(
        db,
        name,
        preparation
    )

    if food:

        result = calculate(
            food,
            grams
        )

        result["requested_name"] = name

        return result

    # AI ESTIMATION FOR UNKNOWN FOOD

    estimate = ai_service.estimate_unknown(
        name,
        grams
    )

    if estimate:

        keys = [
            "calories",
            "protein",
            "carbohydrates",
            "fat",
            "fibre",
            "sugar",
            "saturated_fat",
            "sodium",
            "calcium",
            "iron",
            "potassium",
            "vitamin_c"
        ]

        values = {}

        for k in keys:

            raw = estimate.get(
                "nutrients", {}
            ).get(k)

            try:
                values[k] = (
                    round(float(raw), 2)
                    if raw is not None
                    else None
                )

            except (ValueError, TypeError):
                values[k] = None

        labels = []

        for k, value in values.items():

            unit = (
                "kcal"
                if k == "calories"
                else (
                    "mg"
                    if k in [
                        "sodium",
                        "calcium",
                        "iron",
                        "potassium",
                        "vitamin_c"
                    ]
                    else "g"
                )
            )

            labels.append({
                "key": k,
                "label": k.replace("_", " ").title(),
                "unit": unit,
                "value": value
            })

        return {
            "food_name": name,
            "preparation": preparation or "unknown",
            "category": estimate.get("category", "Other"),
            "serving_grams": grams,
            "nutrients": values,
            "nutrient_labels": labels,
            "source": "AI-generated estimate (not verified against IFCT)",
            "match_type": "ai_estimate",
            "notice": estimate.get(
                "note",
                "AI estimate only; confirm ingredients and preparation."
            )
        }

    raise HTTPException(
        404,
        "Food is not in the local dataset. Add a verified record or configure OPENAI_API_KEY for an AI-assisted estimate."
    )


# --------------------------------------------------
# IMAGE FOOD ANALYSIS
# --------------------------------------------------

@app.post("/api/analyze/image")
async def analyze_image(
    file: UploadFile = File(...),
    serving_grams: float = Form(0),
    db: Session = Depends(get_db)
):

    if file.content_type not in {
        "image/jpeg",
        "image/png",
        "image/webp"
    }:
        raise HTTPException(
            400,
            "Upload JPG, PNG or WEBP."
        )

    data = await file.read()

    if len(data) > int(
        os.getenv("MAX_UPLOAD_MB", "8")
    ) * 1024 * 1024:
        raise HTTPException(
            413,
            "Image is larger than the upload limit."
        )

    suffix = Path(
        file.filename or "meal.jpg"
    ).suffix.lower()

    if suffix not in {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    }:
        suffix = ".jpg"

    path = UPLOADS / (
        uuid.uuid4().hex + suffix
    )

    path.write_bytes(data)

    try:

        detected = ai_service.recognize_photo(path)

        items = detected.get("foods", [])[:8]

        if not items:
            raise HTTPException(
                422,
                "No clear food item detected. Try a closer, brighter photo."
            )

        results = []

        for item in items:

            name = str(
                item.get("name", "")
            ).strip()

            grams = float(
                serving_grams
                if serving_grams > 0 and len(items) == 1
                else item.get("estimated_grams", 100)
            )

            grams = max(
                1,
                min(grams, 3000)
            )

            food = find_food(db, name)

            if food:
                results.append(
                    calculate(food, grams)
                )

            else:
                results.append({
                    "food_name": name,
                    "serving_grams": grams,
                    "match_type": "not_in_database",
                    "notice": "No matching local nutrition record."
                })

        nutrient_keys = [
            "calories",
            "protein",
            "carbohydrates",
            "fat",
            "fibre",
            "sugar",
            "saturated_fat",
            "sodium",
            "calcium",
            "iron",
            "potassium",
            "vitamin_c"
        ]

        totals = {
            k: round(
                sum(
                    x.get("nutrients", {}).get(k, 0) or 0
                    for x in results
                ),
                2
            )
            for k in nutrient_keys
        }

        return {
            "food_name": " + ".join(
                x["food_name"] for x in results
            ),
            "category": "Photo analysis",
            "serving_grams": round(
                sum(x["serving_grams"] for x in results),
                1
            ),
            "items": results,
            "nutrients": totals,
            "match_type": "image_analysis",
            "source": "AI visual recognition + local nutrition records",
            "notice": "Photo portion weights are approximate. Review identified foods and serving sizes.",
            "recognition_notes": detected.get("notes", "")
        }

    except RuntimeError as e:
        raise HTTPException(
            503,
            str(e)
        )

    finally:
        path.unlink(missing_ok=True)


# --------------------------------------------------
# SAVE MEAL
# --------------------------------------------------

@app.post("/api/logs")
def save_log(
    payload: dict,
    db: Session = Depends(get_db)
):

    n = payload.get("nutrients", {})

    try:

        grams = float(
            payload.get("serving_grams", 100)
        )

        if not 0 < grams <= 5000:
            raise ValueError

        row = MealLog(
            food_name=str(
                payload.get("food_name", "Food")
            )[:180],

            serving_grams=grams,

            calories=float(n.get("calories") or 0),
            protein=float(n.get("protein") or 0),
            carbohydrates=float(n.get("carbohydrates") or 0),
            fat=float(n.get("fat") or 0),

            details_json=json.dumps(n)
        )

        db.add(row)
        db.commit()
        db.refresh(row)

        return {
            "id": row.id,
            "food_name": row.food_name
        }

    except (ValueError, TypeError):
        db.rollback()
        raise HTTPException(
            400,
            "Invalid meal information."
        )


# --------------------------------------------------
# GET MEAL HISTORY
# --------------------------------------------------

@app.get("/api/logs")
def logs(
    db: Session = Depends(get_db)
):

    rows = db.query(
        MealLog
    ).order_by(
        desc(MealLog.created_at)
    ).limit(50).all()

    return [
        {
            "id": r.id,
            "food_name": r.food_name,
            "serving_grams": r.serving_grams,
            "calories": r.calories,
            "protein": r.protein,
            "carbohydrates": r.carbohydrates,
            "fat": r.fat,
            "created_at": r.created_at.isoformat()
        }
        for r in rows
    ]


# --------------------------------------------------
# DAILY NUTRITION DASHBOARD
# --------------------------------------------------

@app.get("/api/dashboard/today")
def daily_dashboard(
    db: Session = Depends(get_db)
):

    india = ZoneInfo("Asia/Kolkata")
    now = datetime.now(india)

    start_local = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    end_local = start_local + timedelta(days=1)

    # Convert Indian time boundaries to UTC-naive
    start_utc = start_local.astimezone(
        timezone.utc
    ).replace(tzinfo=None)

    end_utc = end_local.astimezone(
        timezone.utc
    ).replace(tzinfo=None)

    meals = db.query(
        MealLog
    ).filter(
        MealLog.created_at >= start_utc,
        MealLog.created_at < end_utc
    ).order_by(
        desc(MealLog.created_at)
    ).all()

    calories = round(
        sum(m.calories for m in meals), 2
    )

    return {
        "date": now.strftime("%Y-%m-%d"),
        "total_meals": len(meals),
        "calories": calories,
        "protein": round(
            sum(m.protein for m in meals), 2
        ),
        "carbohydrates": round(
            sum(m.carbohydrates for m in meals), 2
        ),
        "fat": round(
            sum(m.fat for m in meals), 2
        ),
        "calorie_target": 2000,
        "calorie_percentage": round(
            min(calories / 2000 * 100, 100), 1
        ),
        "meals": [
            {
                "id": m.id,
                "food_name": m.food_name,
                "calories": m.calories,
                "created_at": m.created_at.isoformat()
            }
            for m in meals
        ]
    }


# --------------------------------------------------
# DELETE MEAL
# --------------------------------------------------

@app.delete("/api/logs/{log_id}")
def remove_log(
    log_id: int,
    db: Session = Depends(get_db)
):

    row = db.query(
        MealLog
    ).filter(
        MealLog.id == log_id
    ).first()

    if not row:
        raise HTTPException(
            404,
            "Meal not found."
        )

    db.delete(row)
    db.commit()

    return {
        "deleted": True
    }


# --------------------------------------------------
# FRONTEND
# --------------------------------------------------

@app.get("/")
def home():

    return FileResponse(
        ROOT / "frontend" / "index.html"
    )


app.mount(
    "/static",
    StaticFiles(
        directory=ROOT / "frontend"
    ),
    name="static"
)
