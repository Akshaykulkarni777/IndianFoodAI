
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base


class Food(Base):
    __tablename__ = "foods"

    __table_args__ = (
        UniqueConstraint(
            "name",
            "preparation",
            name="uq_food_name_preparation"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    name: Mapped[str] = mapped_column(String(180))
    preparation: Mapped[str] = mapped_column(
        String(40), default="standard", nullable=False
    )
    category: Mapped[str] = mapped_column(
        String(80), default="Other"
    )

    # Nutrition values per 100 grams
    calories: Mapped[float | None] = mapped_column(Float, nullable=True)
    protein: Mapped[float | None] = mapped_column(Float, nullable=True)
    carbohydrates: Mapped[float | None] = mapped_column(Float, nullable=True)
    fat: Mapped[float | None] = mapped_column(Float, nullable=True)
    fibre: Mapped[float | None] = mapped_column(Float, nullable=True)
    sugar: Mapped[float | None] = mapped_column(Float, nullable=True)
    saturated_fat: Mapped[float | None] = mapped_column(Float, nullable=True)
    sodium: Mapped[float | None] = mapped_column(Float, nullable=True)
    calcium: Mapped[float | None] = mapped_column(Float, nullable=True)
    iron: Mapped[float | None] = mapped_column(Float, nullable=True)
    potassium: Mapped[float | None] = mapped_column(Float, nullable=True)
    vitamin_c: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Dataset attribution
    source: Mapped[str] = mapped_column(
        String(120), default="Illustrative starter dataset"
    )
    source_url: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )
    confidence: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )


class MealLog(Base):
    __tablename__ = "meal_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    food_name: Mapped[str] = mapped_column(String(180))
    serving_grams: Mapped[float] = mapped_column(Float)

    calories: Mapped[float] = mapped_column(Float)
    protein: Mapped[float] = mapped_column(Float)
    carbohydrates: Mapped[float] = mapped_column(Float)
    fat: Mapped[float] = mapped_column(Float)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    details_json: Mapped[str] = mapped_column(
        Text, default="{}"
    )
