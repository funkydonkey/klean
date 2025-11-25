"""Feedback model."""
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class Feedback(Base, UUIDMixin, TimestampMixin):
    """User feedback on analysis recommendations."""

    __tablename__ = "feedback"

    # Foreign keys
    analysis_id: Mapped[UUID] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Feedback data
    recommendation_index: Mapped[int | None] = mapped_column(Integer)
    rating: Mapped[str] = mapped_column(String(50), nullable=False)  # helpful, not_helpful
    comment: Mapped[str | None] = mapped_column(Text)

    # Relationships
    analysis: Mapped["Analysis"] = relationship("Analysis", back_populates="feedback")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Feedback(analysis_id={self.analysis_id}, rating={self.rating})>"
