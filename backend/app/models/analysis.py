"""Analysis model."""
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class Analysis(Base, UUIDMixin, TimestampMixin):
    """Analysis model for dashboard evaluations."""

    __tablename__ = "analyses"

    # Foreign keys
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    # Image data
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(Text)

    # Context
    dashboard_type: Mapped[str | None] = mapped_column(String(50))
    context: Mapped[str | None] = mapped_column(Text)
    target_audience: Mapped[str | None] = mapped_column(String(50))

    # Status
    status: Mapped[str] = mapped_column(
        String(50), default="pending", nullable=False, index=True
    )  # pending, processing, completed, failed

    # Results
    overall_score: Mapped[int | None] = mapped_column(Integer)
    category_scores: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    recommendations: Mapped[list[dict[str, Any]] | None] = mapped_column(JSONB)

    # Metadata
    processing_time_ms: Mapped[int | None] = mapped_column(Integer)
    model_version: Mapped[str | None] = mapped_column(String(50))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="analyses")
    feedback: Mapped[list["Feedback"]] = relationship(
        "Feedback", back_populates="analysis", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Analysis(id={self.id}, status={self.status}, score={self.overall_score})>"
