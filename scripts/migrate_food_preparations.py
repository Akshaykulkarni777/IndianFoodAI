
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "backend" / "indian_food_ai.db"

db = sqlite3.connect(DB_PATH)

try:
    db.execute("BEGIN IMMEDIATE")

    columns = {
        row[1] for row in db.execute("PRAGMA table_info(foods)")
    }

    if "preparation" in columns:
        raise RuntimeError(
            "Migration already appears to be completed. No changes made."
        )

    before_foods = db.execute(
        "SELECT COUNT(*) FROM foods"
    ).fetchone()[0]

    before_logs = db.execute(
        "SELECT COUNT(*) FROM meal_logs"
    ).fetchone()[0]

    db.execute("""
        CREATE TABLE foods_new (
            id INTEGER NOT NULL PRIMARY KEY,
            name VARCHAR(180) NOT NULL,
            preparation VARCHAR(40) NOT NULL DEFAULT 'standard',
            category VARCHAR(80) NOT NULL DEFAULT 'Other',
            calories FLOAT,
            protein FLOAT,
            carbohydrates FLOAT,
            fat FLOAT,
            fibre FLOAT,
            sugar FLOAT,
            saturated_fat FLOAT,
            sodium FLOAT,
            calcium FLOAT,
            iron FLOAT,
            potassium FLOAT,
            vitamin_c FLOAT,
            source VARCHAR(120) NOT NULL DEFAULT 'Illustrative starter dataset',
            source_url VARCHAR(500),
            confidence VARCHAR(30),
            CONSTRAINT uq_food_name_preparation
                UNIQUE (name, preparation)
        )
    """)

    db.execute("""
        INSERT INTO foods_new (
            id, name, preparation, category,
            calories, protein, carbohydrates, fat,
            fibre, sugar, saturated_fat, sodium,
            calcium, iron, potassium, vitamin_c, source
        )
        SELECT
            id, name, 'standard', category,
            calories, protein, carbohydrates, fat,
            fibre, sugar, saturated_fat, sodium,
            calcium, iron, potassium, vitamin_c, source
        FROM foods
    """)

    db.execute("DROP TABLE foods")
    db.execute("ALTER TABLE foods_new RENAME TO foods")

    db.execute("""
        CREATE INDEX ix_foods_id ON foods (id)
    """)

    after_foods = db.execute(
        "SELECT COUNT(*) FROM foods"
    ).fetchone()[0]

    after_logs = db.execute(
        "SELECT COUNT(*) FROM meal_logs"
    ).fetchone()[0]

    if before_foods != after_foods:
        raise RuntimeError("Food record count changed!")

    if before_logs != after_logs:
        raise RuntimeError("Meal log count changed!")

    db.commit()

    print("MIGRATION SUCCESSFUL!")
    print("Foods before:", before_foods)
    print("Foods after:", after_foods)
    print("Meal logs preserved:", after_logs)

    print("\nNEW FOOD COLUMNS:")
    for row in db.execute("PRAGMA table_info(foods)"):
        print(row[1])

    print("\nINTEGRITY CHECK:")
    print(db.execute("PRAGMA integrity_check").fetchone()[0])

except Exception:
    db.rollback()
    raise

finally:
    db.close()
