from enum import StrEnum


class Role(StrEnum):
    CUSTOMER = "CUSTOMER"
    COMPANY_STAFF = "COMPANY_STAFF"
    ADMIN = "ADMIN"


class ConnectionType(StrEnum):
    RESIDENTIAL = "RESIDENTIAL"
    COMMERCIAL = "COMMERCIAL"
    INDUSTRIAL = "INDUSTRIAL"


class ConnectionStatus(StrEnum):
    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    DISCONNECTED = "DISCONNECTED"


class ReadingSource(StrEnum):
    MANUAL = "MANUAL"
    CUSTOMER_SUBMITTED = "CUSTOMER_SUBMITTED"


class BillStatus(StrEnum):
    UNPAID = "UNPAID"
    PAID = "PAID"
    OVERDUE = "OVERDUE"
    PARTIALLY_PAID = "PARTIALLY_PAID"


class PaymentMethod(StrEnum):
    CARD = "CARD"
    BANK = "BANK"
    WALLET = "WALLET"


class PaymentStatus(StrEnum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"


class ComplaintCategory(StrEnum):
    NO_POWER = "NO_POWER"
    VOLTAGE_ISSUE = "VOLTAGE_ISSUE"
    BILLING = "BILLING"
    METER_FAULT = "METER_FAULT"
    LINE_DAMAGE = "LINE_DAMAGE"
    OTHER = "OTHER"


class ComplaintPriority(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ComplaintStatus(StrEnum):
    OPEN = "OPEN"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"


class LoadSheddingType(StrEnum):
    SCHEDULED = "SCHEDULED"
    EMERGENCY = "EMERGENCY"


class LoadSheddingStatus(StrEnum):
    UPCOMING = "UPCOMING"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class NotificationType(StrEnum):
    BILL_GENERATED = "BILL_GENERATED"
    BILL_OVERDUE = "BILL_OVERDUE"
    PAYMENT_SUCCESS = "PAYMENT_SUCCESS"
    COMPLAINT_UPDATE = "COMPLAINT_UPDATE"
    LOAD_SHEDDING = "LOAD_SHEDDING"
    CONNECTION_STATUS = "CONNECTION_STATUS"
    SYSTEM = "SYSTEM"
