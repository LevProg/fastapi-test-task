from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    building_id: Mapped[int] = mapped_column(ForeignKey("buildings.id", ondelete="RESTRICT"))

    building = relationship("Building", back_populates="organizations")
    phones = relationship(
        "OrganizationPhone",
        back_populates="organization",
        cascade="all,delete-orphan",
    )
    activities = relationship(
        "Activity",
        secondary="organization_activities",
        back_populates="organizations",
    )
