"""Initial schema with seed data.

Revision ID: 20260226_0001
Revises:
Create Date: 2026-02-26 10:05:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20260226_0001"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "activities",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("parent_id", sa.Integer(), nullable=True),
        sa.CheckConstraint("level >= 1 AND level <= 3", name="ck_activity_level_1_3"),
        sa.ForeignKeyConstraint(["parent_id"], ["activities.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("name", "parent_id", name="uq_activity_name_parent"),
    )
    op.create_index("ix_activities_name", "activities", ["name"])

    op.create_table(
        "buildings",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("address", sa.String(length=255), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.UniqueConstraint("address", name="uq_buildings_address"),
    )

    op.create_table(
        "organizations",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("building_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["building_id"], ["buildings.id"], ondelete="RESTRICT"),
    )
    op.create_index("ix_organizations_name", "organizations", ["name"])

    op.create_table(
        "organization_activities",
        sa.Column("organization_id", sa.Integer(), nullable=False),
        sa.Column("activity_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["activity_id"], ["activities.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("organization_id", "activity_id"),
    )

    op.create_table(
        "organization_phones",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("organization_id", sa.Integer(), nullable=False),
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("organization_id", "phone", name="uq_org_phone"),
    )

    activities_table = sa.table(
        "activities",
        sa.column("id", sa.Integer()),
        sa.column("name", sa.String()),
        sa.column("level", sa.Integer()),
        sa.column("parent_id", sa.Integer()),
    )
    buildings_table = sa.table(
        "buildings",
        sa.column("id", sa.Integer()),
        sa.column("address", sa.String()),
        sa.column("latitude", sa.Float()),
        sa.column("longitude", sa.Float()),
    )
    organizations_table = sa.table(
        "organizations",
        sa.column("id", sa.Integer()),
        sa.column("name", sa.String()),
        sa.column("building_id", sa.Integer()),
    )
    organization_phones_table = sa.table(
        "organization_phones",
        sa.column("organization_id", sa.Integer()),
        sa.column("phone", sa.String()),
    )
    organization_activities_table = sa.table(
        "organization_activities",
        sa.column("organization_id", sa.Integer()),
        sa.column("activity_id", sa.Integer()),
    )

    op.bulk_insert(
        activities_table,
        [
            {"id": 1, "name": "Food", "level": 1, "parent_id": None},
            {"id": 2, "name": "Meat products", "level": 2, "parent_id": 1},
            {"id": 3, "name": "Dairy products", "level": 2, "parent_id": 1},
            {"id": 4, "name": "Cars", "level": 1, "parent_id": None},
            {"id": 5, "name": "Trucks", "level": 2, "parent_id": 4},
            {"id": 6, "name": "Passenger cars", "level": 2, "parent_id": 4},
            {"id": 7, "name": "Parts", "level": 3, "parent_id": 6},
            {"id": 8, "name": "Accessories", "level": 3, "parent_id": 6},
        ],
    )

    op.bulk_insert(
        buildings_table,
        [
            {
                "id": 1,
                "address": "Moscow, Lenina 1, office 3",
                "latitude": 55.7558,
                "longitude": 37.6176,
            },
            {
                "id": 2,
                "address": "Moscow, Tverskaya 10",
                "latitude": 55.7650,
                "longitude": 37.6050,
            },
            {
                "id": 3,
                "address": "Saint Petersburg, Nevsky 20",
                "latitude": 59.9343,
                "longitude": 30.3351,
            },
            {
                "id": 4,
                "address": "Novosibirsk, Blyukhera 32/1",
                "latitude": 55.0423,
                "longitude": 82.9344,
            },
        ],
    )

    op.bulk_insert(
        organizations_table,
        [
            {"id": 1, "name": "OOO Roga i Kopyta", "building_id": 1},
            {"id": 2, "name": "Milk Factory 24", "building_id": 2},
            {"id": 3, "name": "Truck Service Pro", "building_id": 3},
            {"id": 4, "name": "AutoLux Parts", "building_id": 2},
            {"id": 5, "name": "Food Market Center", "building_id": 4},
        ],
    )

    op.bulk_insert(
        organization_phones_table,
        [
            {"organization_id": 1, "phone": "2-222-222"},
            {"organization_id": 1, "phone": "3-333-333"},
            {"organization_id": 1, "phone": "8-923-666-13-13"},
            {"organization_id": 2, "phone": "8-800-111-22-33"},
            {"organization_id": 3, "phone": "8-812-777-88-99"},
            {"organization_id": 4, "phone": "8-495-100-20-30"},
            {"organization_id": 5, "phone": "8-383-555-00-11"},
        ],
    )

    op.bulk_insert(
        organization_activities_table,
        [
            {"organization_id": 1, "activity_id": 2},
            {"organization_id": 1, "activity_id": 3},
            {"organization_id": 2, "activity_id": 3},
            {"organization_id": 3, "activity_id": 5},
            {"organization_id": 4, "activity_id": 7},
            {"organization_id": 4, "activity_id": 8},
            {"organization_id": 5, "activity_id": 1},
        ],
    )


def downgrade() -> None:
    op.drop_table("organization_phones")
    op.drop_table("organization_activities")
    op.drop_index("ix_organizations_name", table_name="organizations")
    op.drop_table("organizations")
    op.drop_table("buildings")
    op.drop_index("ix_activities_name", table_name="activities")
    op.drop_table("activities")
