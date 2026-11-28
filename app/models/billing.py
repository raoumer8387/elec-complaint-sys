from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import (
    Base,
    JSONBVariant,
    SoftDeleteMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)
from app.models.enums import (
    BillStatus,
    ConnectionType,
    PaymentMethod,
    PaymentStatus,
    ReadingSource,
)

if TYPE_CHECKING:
    from app.models.company import Company, Connection


class Tariff(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "tariffs"
    __table_args__ = (
        Index("ix_tariffs_company_type_active", "company_id", "connection_type", "is_active"),
    )

    company_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    connection_type: Mapped[ConnectionType] = mapped_column(
        SAEnum(ConnectionType, native_enum=False, length=32), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    fixed_charge: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    tax_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    late_fee_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=Decimal("5.00"), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    company: Mapped["Company"] = relationship("Company", back_populates="tariffs")
    slabs: Mapped[list["TariffSlab"]] = relationship(
        "TariffSlab",
        back_populates="tariff",
        cascade="all, delete-orphan",
        order_by="TariffSlab.from_unit",
    )


class TariffSlab(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "tariff_slabs"
    __table_args__ = (Index("ix_tariff_slabs_tariff_from", "tariff_id", "from_unit"),)

    tariff_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("tariffs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    from_unit: Mapped[int] = mapped_column(Integer, nullable=False)
    to_unit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rate_per_unit: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)

    tariff: Mapped[Tariff] = relationship("Tariff", back_populates="slabs")


class MeterReading(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "meter_readings"
    __table_args__ = (
        Index("ix_meter_readings_connection_date", "connection_id", "reading_date"),
    )

    connection_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("connections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reading_date: Mapped[date] = mapped_column(Date, nullable=False)
    reading_value: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    units_consumed: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    recorded_by: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    source: Mapped[ReadingSource] = mapped_column(
        SAEnum(ReadingSource, native_enum=False, length=32), nullable=False
    )
    photo_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    connection: Mapped["Connection"] = relationship("Connection", back_populates="readings")


class Bill(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "bills"
    __table_args__ = (
        UniqueConstraint("connection_id", "billing_month", name="uq_bills_connection_billing_month"),
        Index("ix_bills_billing_month_status", "billing_month", "status"),
        Index("ix_bills_due_date_status", "due_date", "status"),
    )

    connection_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("connections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    billing_month: Mapped[date] = mapped_column(Date, nullable=False)
    units_consumed: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    energy_charge: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    fixed_charge: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    late_fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    amount_paid: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=Decimal("0.00"), nullable=False
    )
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[BillStatus] = mapped_column(
        SAEnum(BillStatus, native_enum=False, length=32),
        default=BillStatus.UNPAID,
        nullable=False,
        index=True,
    )
    breakdown: Mapped[dict[str, Any]] = mapped_column(JSONBVariant, nullable=False, default=dict)

    connection: Mapped["Connection"] = relationship("Connection", back_populates="bills")
    payments: Mapped[list["Payment"]] = relationship(
        "Payment", back_populates="bill", cascade="all, delete-orphan"
    )


class Payment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "payments"
    __table_args__ = (
        Index("ix_payments_bill_status", "bill_id", "status"),
        Index("ix_payments_customer_created", "customer_id", "created_at"),
    )

    bill_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("bills.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    customer_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    method: Mapped[PaymentMethod] = mapped_column(
        SAEnum(PaymentMethod, native_enum=False, length=32),
        default=PaymentMethod.CARD,
        nullable=False,
    )
    status: Mapped[PaymentStatus] = mapped_column(
        SAEnum(PaymentStatus, native_enum=False, length=32),
        default=PaymentStatus.PENDING,
        nullable=False,
        index=True,
    )
    gateway_ref: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    bill: Mapped[Bill] = relationship("Bill", back_populates="payments")
