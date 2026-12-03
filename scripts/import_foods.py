
import csv
import sys
import math
from pathlib import Path

from sqlalchemy import func

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.database import SessionLocal
from backend.app.models import Food


SOURCE_NAME = "Katori Indian Food Nutrition Dataset"

PREPARATION_TYPES = {"home", "restaurant", "dhaba"}

NUTRIENT_FIELDS = {
    "calories": "kcal_per_100g",
    "protein": "protein_g_per_100g",
    "carbohydrates": "carbs_g_per_100g",
    "fat": "fat_g_per_100g",
}


def number_value(record, column, food_name):
    raw = (record.get(column) or "").strip()

    if not raw:
        raise ValueError(
            f"Missing value for {food_name}: {column}"
        )

    try:
        value = float(raw)
    except ValueError:
        raise ValueError(
            f"Invalid number for {food_name}: {column}={raw}"
        )

    if not math.isfinite(value) or value < 0:
        raise ValueError(
            f"Invalid negative or non-finite value: {food_name}, {column}"
        )

    return value


if len(sys.argv) < 2:
    raise SystemExit(
        "Usage: python scripts/import_foods.py data/katori_indian_foods_raw.csv"
    )

file_path = Path(sys.argv[1])

if not file_path.is_absolute():
    file_path = ROOT / file_path

if not file_path.exists():
    raise SystemExit(f"File not found: {file_path}")


db = SessionLocal()

added = 0
updated = 0
skipped = 0
seen = set()

try:
    with file_path.open(
        newline="",
        encoding="utf-8-sig"
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        required_columns = {
            "dish",
            "family",
            "preparation",
            "kcal_per_100g",
            "protein_g_per_100g",
            "carbs_g_per_100g",
            "fat_g_per_100g",
            "confidence",
            "url",
        }

        missing = required_columns - set(reader.fieldnames or [])

        if missing:
            raise ValueError(
                f"CSV is missing columns: {', '.join(sorted(missing))}"
            )

        for record in reader:
            name = " ".join(
                (record.get("dish") or "").strip().split()
            )

            preparation = (
                record.get("preparation") or ""
            ).strip().lower()

            if not name:
                skipped += 1
                continue

            if preparation not in PREPARATION_TYPES:
                raise ValueError(
                    f"Invalid preparation for {name}: {preparation}"
                )

            identity = (name.casefold(), preparation)

            if identity in seen:
                raise ValueError(
                    f"Duplicate food and preparation in CSV: {name} ({preparation})"
                )

            seen.add(identity)

            data = {
                "name": name,
                "preparation": preparation,
                "category": (
                    record.get("family") or "Other"
                ).strip() or "Other",
                "source": SOURCE_NAME,
                "source_url": (
                    record.get("url") or ""
                ).strip() or None,
                "confidence": (
                    record.get("confidence") or ""
                ).strip() or None,
            }

            for field, column in NUTRIENT_FIELDS.items():
                data[field] = number_value(
                    record, column, name
                )

            food = (
                db.query(Food)
                .filter(
                    func.lower(Food.name) == name.casefold(),
                    func.lower(Food.preparation) == preparation
                )
                .first()
            )

            if food:
                for key, value in data.items():
                    setattr(food, key, value)

                updated += 1

            else:
                db.add(Food(**data))
                added += 1

    db.commit()

    print("\nIMPORT COMPLETED SUCCESSFULLY")
    print("-----------------------------")
    print(f"New records added: {added}")
    print(f"Existing records updated: {updated}")
    print(f"Rows skipped: {skipped}")
    print(f"Total CSV records processed: {added + updated}")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
