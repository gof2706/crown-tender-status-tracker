import enum
import datetime as dt

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TenderStatus(str, enum.Enum):
    DRAFT = "Черновик"
    ACTIVE = "Активен"
    WON = "Выигран"
    LOST = "Проигран"


class Tender(Base):
    __tablename__ = "tenders"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    budget: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    status: Mapped[TenderStatus] = mapped_column(
        Enum(TenderStatus, name="tender_status", native_enum=False, length=32),
        nullable=False,
        default=TenderStatus.DRAFT,
    )
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    history: Mapped[list["TenderStatusHistory"]] = relationship(
        back_populates="tender",
        cascade="all, delete-orphan",
        order_by="TenderStatusHistory.changed_at",
    )


class TenderStatusHistory(Base):
    __tablename__ = "tender_status_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    tender_id: Mapped[int] = mapped_column(ForeignKey("tenders.id", ondelete="CASCADE"))
    old_status: Mapped[TenderStatus | None] = mapped_column(
        Enum(TenderStatus, name="tender_status", native_enum=False, length=32), nullable=True
    )
    new_status: Mapped[TenderStatus] = mapped_column(
        Enum(TenderStatus, name="tender_status", native_enum=False, length=32), nullable=False
    )
    changed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    changed_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    tender: Mapped["Tender"] = relationship(back_populates="history")
