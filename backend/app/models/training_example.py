"""Training example model."""
from typing import Any
from uuid import UUID

from sqlalchemy import ARRAY, CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class TrainingExample(Base, UUIDMixin, TimestampMixin):
    """Training example model for fine-tuning."""

    __tablename__ = "training_examples"

    # Image data
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(Text)

    # Classification
    category: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # good, bad, neutral
    dashboard_type: Mapped[str | None] = mapped_column(String(50), index=True)

    # Quality assessment
    quality_score: Mapped[int | None] = mapped_column(Integer)

    # Annotations and tags
    annotations: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(Text))

    # Vector embedding for similarity search (stored in Qdrant, reference only)
    embedding_id: Mapped[str | None] = mapped_column(String(255))

    # Creator
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)

    # Relationships
    creator: Mapped["User"] = relationship(
        "User", back_populates="training_examples", foreign_keys=[created_by]
    )

    # Constraints
    __table_args__ = (
        CheckConstraint(
            "quality_score >= 1 AND quality_score <= 5", name="quality_score_range"
        ),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<TrainingExample(category={self.category}, score={self.quality_score})>"
