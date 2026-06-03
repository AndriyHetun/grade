from sqlalchemy import Boolean, Enum as SAEnum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import MilitaryRank
from app.database import Base


class Position(Base):
    __tablename__ = "positions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    rank_min: Mapped[MilitaryRank] = mapped_column(
        SAEnum(MilitaryRank, name="militaryrank"), nullable=False
    )
    rank_max: Mapped[MilitaryRank] = mapped_column(
        SAEnum(MilitaryRank, name="militaryrank"), nullable=False
    )
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_occupied: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    unit = relationship("Unit", lazy="joined")
