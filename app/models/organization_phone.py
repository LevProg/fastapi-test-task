from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class OrganizationPhone(Base):
    __tablename__ = "organization_phones"
    __table_args__ = (UniqueConstraint("organization_id", "phone", name="uq_org_phone"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    phone: Mapped[str] = mapped_column(String(32), nullable=False)

    organization = relationship("Organization", back_populates="phones")
