from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.models.association import organization_activities
from app.models.building import Building
from app.models.organization import Organization
from app.schemas.activity import ActivityOut
from app.schemas.building import BuildingOut
from app.schemas.organization import OrganizationOut
from app.services.geo import haversine_km


def base_organization_stmt() -> Select[tuple[Organization]]:
    return select(Organization).options(
        joinedload(Organization.building),
        selectinload(Organization.phones),
        selectinload(Organization.activities),
    )


def to_organization_out(org: Organization) -> OrganizationOut:
    return OrganizationOut(
        id=org.id,
        name=org.name,
        building=BuildingOut.model_validate(org.building, from_attributes=True),
        phones=[phone.phone for phone in org.phones],
        activities=[
            ActivityOut.model_validate(activity, from_attributes=True)
            for activity in sorted(org.activities, key=lambda item: item.id)
        ],
    )


def organizations_to_schema(items: list[Organization]) -> list[OrganizationOut]:
    return [to_organization_out(item) for item in items]


async def get_organization_or_none(db: AsyncSession, organization_id: int) -> Organization | None:
    stmt = base_organization_stmt().where(Organization.id == organization_id)
    result = await db.scalars(stmt)
    return result.unique().one_or_none()


async def list_organizations_by_building(db: AsyncSession, building_id: int) -> list[Organization]:
    stmt = base_organization_stmt().where(Organization.building_id == building_id).order_by(Organization.id)
    result = await db.scalars(stmt)
    return list(result.unique().all())


async def list_organizations_by_name(db: AsyncSession, query: str) -> list[Organization]:
    like_pattern = f"%{query}%"
    stmt = (
        base_organization_stmt()
        .where(Organization.name.ilike(like_pattern))
        .order_by(Organization.name.asc())
    )
    result = await db.scalars(stmt)
    return list(result.unique().all())


async def list_organizations_by_activity_ids(db: AsyncSession, activity_ids: list[int]) -> list[Organization]:
    stmt = (
        base_organization_stmt()
        .join(organization_activities, Organization.id == organization_activities.c.organization_id)
        .where(organization_activities.c.activity_id.in_(activity_ids))
        .order_by(Organization.id.asc())
        .distinct()
    )
    result = await db.scalars(stmt)
    return list(result.unique().all())


async def list_organizations_in_radius(db: AsyncSession, lat: float, lon: float, radius_km: float) -> list[Organization]:
    result = await db.scalars(select(Building))
    buildings = list(result.all())
    # Для тестового задания такая фильтрация в памяти допустима;
    # в production её стоит перенести на уровень базы данных с геохешированием.
    building_ids = [
        building.id
        for building in buildings
        if haversine_km(lat, lon, building.latitude, building.longitude) <= radius_km
    ]
    if not building_ids:
        return []
    stmt = base_organization_stmt().where(Organization.building_id.in_(building_ids)).order_by(Organization.id)
    result = await db.scalars(stmt)
    return list(result.unique().all())


async def list_organizations_in_rectangle(
    db: AsyncSession,
    min_lat: float,
    max_lat: float,
    min_lon: float,
    max_lon: float,
) -> list[Organization]:
    stmt = (
        base_organization_stmt()
        .join(Organization.building)
        .where(
            Building.latitude >= min_lat,
            Building.latitude <= max_lat,
            Building.longitude >= min_lon,
            Building.longitude <= max_lon,
        )
        .order_by(Organization.id.asc())
    )
    result = await db.scalars(stmt)
    return list(result.unique().all())
