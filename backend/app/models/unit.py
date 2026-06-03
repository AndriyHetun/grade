from datetime import datetime

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import UnitType
from app.database import Base


class Unit(Base):
    __tablename__ = "units"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    short_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("units.id", ondelete="CASCADE"), nullable=True
    )
    unit_type: Mapped[UnitType] = mapped_column(
        SAEnum(UnitType, name="unittype"),
        nullable=False,
        default=UnitType.DEPARTMENT,
    )
    commander_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    staff_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )

    parent = relationship("Unit", remote_side=[id], back_populates="children")
    children = relationship(
        "Unit",
        back_populates="parent",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
