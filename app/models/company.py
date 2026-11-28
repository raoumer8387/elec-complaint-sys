from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    Boolean,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import ConnectionStatus, ConnectionType

if TYPE_CHECKING:
    from app.models.billing import Bill, MeterReading, Tariff
    from app.models.user import User


class Company(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    contact_email: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(32), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    staff_members: Mapped[list["User"]] = relationship("User", back_populates="company")
    areas: Mapped[list["Area"]] = relationship("Area", back_populates="company")
    connections: Mapped[list["Connection"]] = relationship("Connection", back_populates="company")
    tariffs: Mapped[list["Tariff"]] = relationship("Tariff", back_populates="company")


class Area(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "areas"
    __table_args__ = (
        UniqueConstraint("company_id", "feeder_code", name="uq_areas_company_feeder_code"),
        Index("ix_areas_company_city", "company_id", "city"),
    )

    company_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(128), nullable=False)
    feeder_code: Mapped[str] = mapped_column(String(64), nullable=False)

    company: Mapped[Company] = relationship("Company", back_populates="areas")
    connections: Mapped[list["Connection"]] = relationship("Connection", back_populates="area")


class Connection(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "connections"
    __table_args__ = (
        Index("ix_connections_company_area", "company_id", "area_id"),
        Index("ix_connections_customer_status", "customer_id", "status"),
    )

    customer_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    company_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    area_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("areas.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    meter_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    connection_type: Mapped[ConnectionType] = mapped_column(
        SAEnum(ConnectionType, native_enum=False, length=32), nullable=False
    )
    address: Mapped[str] = mapped_column(Text, nullable=False)
    sanctioned_load_kw: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[ConnectionStatus] = mapped_column(
        SAEnum(ConnectionStatus, native_enum=False, length=32),
        default=ConnectionStatus.PENDING,
        nullable=False,
        index=True,
    )

    customer: Mapped["User"] = relationship(
        "User", back_populates="connections", foreign_keys=[customer_id]
    )
    company: Mapped[Company] = relationship("Company", back_populates="connections")
    area: Mapped[Area] = relationship("Area", back_populates="connections")
    readings: Mapped[list["MeterReading"]] = relationship(
        "MeterReading", back_populates="connection", cascade="all, delete-orphan"
    )
    bills: Mapped[list["Bill"]] = relationship(
        "Bill", back_populates="connection", cascade="all, delete-orphan"
    )
