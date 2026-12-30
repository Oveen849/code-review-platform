import os
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

DEFAULT_URL = f"sqlite:///{Path(__file__).with_name('reviews.db')}"
engine = create_engine(os.getenv("DATABASE_URL", DEFAULT_URL))


class Base(DeclarativeBase):
    pass


class Scan(Base):
    __tablename__ = "scans"

    id: Mapped[int] = mapped_column(primary_key=True)
    repo_url: Mapped[str]
    status: Mapped[str]
    score: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    issues: Mapped[list["Issue"]] = relationship()


class Issue(Base):
    __tablename__ = "issues"

    id: Mapped[int] = mapped_column(primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"))
    file_path: Mapped[str]
    line_number: Mapped[int]
    tool: Mapped[str]
    severity: Mapped[str]
    message: Mapped[str]
    explanation: Mapped[str | None]
    suggested_fix: Mapped[str | None]
    verification_status: Mapped[str] = mapped_column(default="Not checked")


Base.metadata.create_all(engine)


def save_scan(repo_url: str, issues: list[dict], score: int) -> int:
    with Session(engine) as session:
        scan = Scan(repo_url=repo_url, status="completed", score=score)
        scan.issues = [Issue(**issue) for issue in issues]
        session.add(scan)
        session.commit()
        return scan.id


def get_scan(scan_id: int) -> dict | None:
    with Session(engine) as session:
        scan = session.get(Scan, scan_id)
        if scan is None:
            return None
        return {
            "id": scan.id,
            "repo_url": scan.repo_url,
            "status": scan.status,
            "score": scan.score,
            "created_at": scan.created_at,
        }


def get_issues(scan_id: int) -> list[dict] | None:
    with Session(engine) as session:
        scan = session.get(Scan, scan_id)
        if scan is None:
            return None
        return [
            {
                "id": issue.id,
                "file_path": issue.file_path,
                "line_number": issue.line_number,
                "tool": issue.tool,
                "severity": issue.severity,
                "message": issue.message,
                "verification_status": issue.verification_status,
            }
            for issue in scan.issues
        ]