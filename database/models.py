from sqlalchemy import (
    BigInteger, Boolean, Column, DateTime, Enum, Float,
    ForeignKey, Integer, String, Text, func, ARRAY
)
from sqlalchemy.orm import DeclarativeBase, relationship
import enum


class Base(DeclarativeBase):
    pass


# ── Enums ──────────────────────────────────────────────────────────────────────

class Language(str, enum.Enum):
    UZ = "uz"
    RU = "ru"
    EN = "en"


class UserRole(str, enum.Enum):
    APPLICANT   = "applicant"
    OPERATOR    = "operator"
    VIEWER      = "viewer"
    FINANCE     = "finance"
    ADMIN       = "admin"
    SUPER_ADMIN = "super_admin"


class ApplicationStatus(str, enum.Enum):
    NEW                  = "new"
    ASSIGNED             = "assigned"
    IN_PROGRESS          = "in_progress"
    WAITING_PAYMENT      = "waiting_payment"
    PAYMENT_REVIEW       = "payment_review"
    PAYMENT_CONFIRMED    = "payment_confirmed"
    DOCS_REVIEW          = "docs_review"
    CORRECTION_NEEDED    = "correction_needed"
    DOCS_CONFIRMED       = "docs_confirmed"
    EXAM_SCHEDULED       = "exam_scheduled"
    EXAM_PASSED          = "exam_passed"
    RESULT_SENT          = "result_sent"
    COMPLETED            = "completed"
    REJECTED             = "rejected"


class Direction(str, enum.Enum):
    IT                       = "IT"
    AI_DATA_SCIENCE          = "Artificial Intelligence & Data Science"
    CYBERSECURITY_BLOCKCHAIN = "Cybersecurity & Blockchain"
    BUSINESS_ADMINISTRATION  = "Business Administration"
    ECONOMICS                = "Economics"
    TOURISM                  = "Tourism"
    ENGLISH_LANGUAGE         = "English Language"


class EducationStatus(str, enum.Enum):
    SCHOOL     = "school"
    LYCEUM     = "lyceum"
    UNIVERSITY = "university"
    WORKING    = "working"
    OTHER      = "other"


class CertType(str, enum.Enum):
    IELTS  = "IELTS"
    CEFR   = "CEFR"
    OTHER  = "other"
    NONE   = "none"


# ── Models ─────────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id                    = Column(BigInteger, primary_key=True)
    username              = Column(String(64), nullable=True)
    telegram_first_name   = Column(String(100), nullable=True)
    telegram_last_name    = Column(String(100), nullable=True)
    full_name             = Column(String(100), nullable=True)
    language      = Column(Enum(Language), default=Language.UZ)
    role          = Column(Enum(UserRole), default=UserRole.APPLICANT)
    is_blocked    = Column(Boolean, default=False)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())
    updated_at    = Column(DateTime(timezone=True), onupdate=func.now())

    applications  = relationship("Application", back_populates="user", foreign_keys="Application.user_id")
    assigned_apps = relationship("Application", back_populates="operator", foreign_keys="Application.operator_id")
    stats         = relationship("OperatorStats", back_populates="operator", uselist=False)


class Application(Base):
    __tablename__ = "applications"

    id              = Column(Integer, primary_key=True, autoincrement=True)
    user_id         = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    operator_id     = Column(BigInteger, ForeignKey("users.id"), nullable=True)

    # Personal info
    full_name       = Column(String(100), nullable=False)
    phone           = Column(String(20), nullable=False)
    age             = Column(Integer, nullable=False)
    education       = Column(Enum(EducationStatus), nullable=False)
    direction       = Column(String(200), nullable=False)

    # Passport — supports multiple photos
    passport_type      = Column(String(10))           # "image" | "number"
    passport_file_ids  = Column(Text, nullable=True)  # JSON list of file_ids
    passport_number    = Column(String(20))

    # Certificate
    cert_type       = Column(Enum(CertType), default=CertType.NONE)
    cert_level      = Column(String(10))
    cert_name       = Column(String(100))
    cert_result     = Column(String(50))
    cert_input_type = Column(String(10))              # "image" | "id"
    cert_file_id    = Column(String(200))
    cert_id_number  = Column(String(50))

    # Exam
    exam_date       = Column(String(20))

    # Contact time
    contact_time    = Column(String(100))
    email           = Column(String(200), nullable=True)

    # Payment
    payment_amount           = Column(Float, default=0)
    payment_method           = Column(String(20))     # "payme" | "click"
    payment_receipt_file_id  = Column(String(200))
    payment_confirmed        = Column(Boolean, default=False)

    # Group message tracking (for editing card after status changes)
    group_message_id  = Column(Integer, nullable=True)
    group_chat_id     = Column(BigInteger, nullable=True)

    # Status & meta
    status            = Column(Enum(ApplicationStatus), default=ApplicationStatus.NEW)
    admin_comment     = Column(Text, nullable=True)
    exam_result       = Column(Text, nullable=True)
    sheet_row         = Column(Integer, nullable=True)

    created_at        = Column(DateTime(timezone=True), server_default=func.now())
    updated_at        = Column(DateTime(timezone=True), onupdate=func.now())

    user      = relationship("User", back_populates="applications", foreign_keys=[user_id])
    operator  = relationship("User", back_populates="assigned_apps", foreign_keys=[operator_id])
    logs      = relationship("ApplicationLog", back_populates="application")


class ApplicationLog(Base):
    __tablename__ = "application_logs"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    changed_by     = Column(BigInteger, ForeignKey("users.id"), nullable=True)
    old_status     = Column(String(50))
    new_status     = Column(String(50))
    comment        = Column(Text, nullable=True)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())

    application = relationship("Application", back_populates="logs")


class OperatorStats(Base):
    __tablename__ = "operator_stats"

    id                   = Column(Integer, primary_key=True, autoincrement=True)
    operator_id          = Column(BigInteger, ForeignKey("users.id"), unique=True)
    total_assigned       = Column(Integer, default=0)
    total_completed      = Column(Integer, default=0)
    total_rejected       = Column(Integer, default=0)
    total_in_progress    = Column(Integer, default=0)
    avg_processing_hours = Column(Float, default=0.0)
    payments_confirmed   = Column(Integer, default=0)
    exams_scheduled      = Column(Integer, default=0)
    updated_at           = Column(DateTime(timezone=True), onupdate=func.now())

    operator = relationship("User", back_populates="stats")


class BotSettings(Base):
    __tablename__ = "bot_settings"

    key        = Column(String(100), primary_key=True)
    value      = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Broadcast(Base):
    __tablename__ = "broadcasts"

    id                = Column(Integer, primary_key=True, autoincrement=True)
    sender_id         = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    news_post_id      = Column(Integer, ForeignKey("news_posts.id"), nullable=True)
    audience_type     = Column(String(32), nullable=False, default="all")
    audience_label    = Column(String(200), nullable=False, default="")
    audience_meta     = Column(Text, nullable=True)
    content_type      = Column(String(32), nullable=False, default="text")
    message_text      = Column(Text, nullable=True)
    attachment_meta   = Column(Text, nullable=True)
    total_recipients  = Column(Integer, default=0)
    sent_count        = Column(Integer, default=0)
    failed_count      = Column(Integer, default=0)
    group_message_id  = Column(Integer, nullable=True)
    group_chat_id     = Column(BigInteger, nullable=True)
    created_at        = Column(DateTime(timezone=True), server_default=func.now())

    news_post         = relationship("NewsPost", back_populates="broadcasts", foreign_keys=[news_post_id])
    recipients        = relationship("BroadcastRecipient", back_populates="broadcast")


class NewsPost(Base):
    __tablename__ = "news_posts"

    id                = Column(Integer, primary_key=True, autoincrement=True)
    title_json        = Column(Text, nullable=False, default='{"uz":"","ru":"","en":""}')
    short_desc_json   = Column(Text, nullable=True)
    body_json         = Column(Text, nullable=False, default='{"uz":"","ru":"","en":""}')
    attachment_type   = Column(String(20), nullable=True)
    attachment_meta   = Column(Text, nullable=True)
    is_active         = Column(Boolean, default=True)
    is_pinned         = Column(Boolean, default=False)
    is_important      = Column(Boolean, default=False)
    category          = Column(String(32), nullable=False, default="general")
    author_id         = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    published_at      = Column(DateTime(timezone=True), server_default=func.now())
    created_at        = Column(DateTime(timezone=True), server_default=func.now())
    updated_at        = Column(DateTime(timezone=True), onupdate=func.now())

    author            = relationship("User", foreign_keys=[author_id])
    broadcasts        = relationship("Broadcast", back_populates="news_post", foreign_keys="Broadcast.news_post_id")


class BroadcastRecipient(Base):
    __tablename__ = "broadcast_recipients"

    id                  = Column(Integer, primary_key=True, autoincrement=True)
    broadcast_id        = Column(Integer, ForeignKey("broadcasts.id"), nullable=False)
    user_id             = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    telegram_username   = Column(String(64), nullable=True)
    telegram_first_name = Column(String(100), nullable=True)
    telegram_last_name  = Column(String(100), nullable=True)
    phone               = Column(String(20), nullable=True)
    application_status  = Column(String(50), nullable=True)
    user_language       = Column(String(5), nullable=True)
    delivery_status     = Column(String(20), nullable=False, default="pending")
    error_reason        = Column(Text, nullable=True)
    message_id          = Column(Integer, nullable=True)
    acknowledged_at     = Column(DateTime(timezone=True), nullable=True)

    broadcast           = relationship("Broadcast", back_populates="recipients")
    user                = relationship("User", foreign_keys=[user_id])


class ScheduledBroadcast(Base):
    __tablename__ = "scheduled_broadcasts"

    id                = Column(Integer, primary_key=True, autoincrement=True)
    schedule_type     = Column(String(16), nullable=False)  # news | broadcast
    news_post_id      = Column(Integer, ForeignKey("news_posts.id"), nullable=True)
    sender_id         = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    audience_type     = Column(String(32), nullable=False, default="all")
    audience_label    = Column(String(200), nullable=False, default="")
    audience_meta     = Column(Text, nullable=True)
    content_type      = Column(String(32), nullable=False, default="text")
    message_text      = Column(Text, nullable=True)
    attachment_meta   = Column(Text, nullable=True)
    from_chat_id      = Column(BigInteger, nullable=True)
    from_message_id   = Column(Integer, nullable=True)
    do_broadcast      = Column(Boolean, default=False)
    with_ack_button   = Column(Boolean, default=True)
    scheduled_at      = Column(DateTime(timezone=True), nullable=False)
    status            = Column(String(16), nullable=False, default="scheduled")
    error_reason      = Column(Text, nullable=True)
    broadcast_id      = Column(Integer, ForeignKey("broadcasts.id"), nullable=True)
    created_at        = Column(DateTime(timezone=True), server_default=func.now())
    sent_at           = Column(DateTime(timezone=True), nullable=True)
    updated_at        = Column(DateTime(timezone=True), onupdate=func.now())

    news_post         = relationship("NewsPost", foreign_keys=[news_post_id])
    sender            = relationship("User", foreign_keys=[sender_id])


class Reminder(Base):
    __tablename__ = "reminders"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    user_id        = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=True)
    remind_at      = Column(DateTime(timezone=True), nullable=False)
    message_key    = Column(String(100))
    is_sent        = Column(Boolean, default=False)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())
