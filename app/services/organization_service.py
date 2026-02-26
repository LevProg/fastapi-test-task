from sqlalchemy import Select, select
from sqlalchemy.orm import Session, joinedload, selectinload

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


def get_organization_or_none(db: Session, organization_id: int) -> Organization | None:
    stmt = base_organization_stmt().where(Organization.id == organization_id)
    return db.scalars(stmt).unique().one_or_none()


def list_organizations_by_building(db: Session, building_id: int) -> list[Organization]:
    stmt = base_organization_stmt().where(Organization.building_id == building_id).order_by(Organization.id)
    return list(db.scalars(stmt).unique().all())


def list_organizations_by_name(db: Session, query: str) -> list[Organization]:
    like_pattern = f"%{query}%"
    stmt = (
        base_organization_stmt()
        .where(Organization.name.ilike(like_pattern))
        .order_by(Organization.name.asc())
    )
    return list(db.scalars(stmt).unique().all())


def list_organizations_by_activity_ids(db: Session, activity_ids: list[int]) -> list[Organization]:
    stmt = (
        base_organization_stmt()
        .join(organization_activities, Organization.id == organization_activities.c.organization_id)
        .where(organization_activities.c.activity_id.in_(activity_ids))
        .order_by(Organization.id.asc())
        .distinct()
    )
    return list(db.scalars(stmt).unique().all())


def list_organizations_in_radius(db: Session, lat: float, lon: float, radius_km: float) -> list[Organization]:
    buildings = list(db.scalars(select(Building)).all())
    building_ids = [
        building.id
        for building in buildings
        if haversine_km(lat, lon, building.latitude, building.longitude) <= radius_km
    ]
    if not building_ids:
        return []
    stmt = base_organization_stmt().where(Organization.building_id.in_(building_ids)).order_by(Organization.id)
    return list(db.scalars(stmt).unique().all())


def list_organizations_in_rectangle(
    db: Session,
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
    return list(db.scalars(stmt).unique().all())
