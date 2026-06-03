from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum as SAEnum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import (
    ClearanceLevel,
    ContractType,
    MilitaryRank,
    PersonnelCategory,
    PersonnelStatus,
)
from app.database import Base


class Personnel(Base):
    __tablename__ = "personnel"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    gender: Mapped[str | None] = mapped_column(String(1), nullable=True)
    tax_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    emergency_contact: Mapped[str | None] = mapped_column(String(500), nullable=True)

    military_id: Mapped[str | None] = mapped_column(
        String(50), unique=True, nullable=True, index=True
    )
    vos_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    shpk_code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    rank: Mapped[MilitaryRank] = mapped_column(
        SAEnum(MilitaryRank, name="militaryrank"), nullable=False
    )
    unit_id: Mapped[int | None] = mapped_column(
        ForeignKey("units.id", ondelete="SET NULL"), nullable=True
    )
    position_id: Mapped[int | None] = mapped_column(
        ForeignKey("positions.id", ondelete="SET NULL"), nullable=True
    )

    clearance_level: Mapped[ClearanceLevel] = mapped_column(
        SAEnum(ClearanceLevel, name="clearancelevel"),
        nullable=False,
        default=ClearanceLevel.NONE,
    )
    clearance_expires: Mapped[date | None] = mapped_column(Date, nullable=True)

    education: Mapped[str | None] = mapped_column(String(500), nullable=True)
    graduation_year: Mapped[int | None] = mapped_column(Integer, nullable=True)

    status: Mapped[PersonnelStatus] = mapped_column(
        SAEnum(PersonnelStatus, name="personnelstatus"),
        nullable=False,
        default=PersonnelStatus.ACTIVE,
    )
    category: Mapped[PersonnelCategory] = mapped_column(
        SAEnum(PersonnelCategory, name="personnelcategory"),
        nullable=False,
        default=PersonnelCategory.PERMANENT,
    )

    contract_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    contract_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    contract_type: Mapped[ContractType | None] = mapped_column(
        SAEnum(ContractType, name="contracttype"), nullable=True
    )

    hire_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    dismiss_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    unit = relationship("Unit", lazy="joined")
    position = relationship("Position", lazy="joined")
