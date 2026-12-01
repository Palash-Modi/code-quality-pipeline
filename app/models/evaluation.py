from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class CodeEvaluation(Base):
    __tablename__ = "code_evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    repository: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    commit_sha: Mapped[str] = mapped_column(String(64), nullable=False)
    branch: Mapped[str] = mapped_column(String(120), nullable=False, default="main")
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    lint_issues: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    type_errors: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    test_coverage: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )