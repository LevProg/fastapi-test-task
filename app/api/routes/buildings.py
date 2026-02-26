from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import ApiKeyDep
from app.db.session import get_db
from app.models.building import Building
from app.schemas.building import BuildingOut
from app.schemas.organization import OrganizationOut
from app.services.organization_service import list_organizations_by_building, organizations_to_schema

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.get("/", response_model=list[BuildingOut], summary="List all buildings")
def list_buildings(
    _: ApiKeyDep,
    db: Session = Depends(get_db),
) -> list[BuildingOut]:
    items = list(db.scalars(select(Building).order_by(Building.id.asc())).all())
    return [BuildingOut.model_validate(item, from_attributes=True) for item in items]


@router.get(
    "/{building_id}/organizations",
    response_model=list[OrganizationOut],
    summary="List organizations located in a specific building",
)
def list_building_organizations(
    _: ApiKeyDep,
    building_id: int,
    db: Session = Depends(get_db),
) -> list[OrganizationOut]:
    building = db.get(Building, building_id)
    if not building:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Building with id={building_id} was not found",
        )
    organizations = list_organizations_by_building(db, building_id)
    return organizations_to_schema(organizations)
