from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import ApiKeyDep
from app.db.session import get_db
from app.models.building import Building
from app.schemas.building import BuildingOut
from app.schemas.organization import OrganizationOut
from app.services.organization_service import list_organizations_by_building, organizations_to_schema

router = APIRouter(prefix="/buildings", tags=["buildings"])

AUTH_ERROR_RESPONSE = {401: {"description": "Missing or invalid X-API-Key header."}}
BUILDING_NOT_FOUND_RESPONSE = {404: {"description": "Building was not found."}}


@router.get(
    "/",
    response_model=list[BuildingOut],
    summary="List all buildings",
    description="Returns all buildings available in the directory.",
    responses=AUTH_ERROR_RESPONSE,
)
async def list_buildings(
    _: ApiKeyDep,
    db: AsyncSession = Depends(get_db),
) -> list[BuildingOut]:
    result = await db.scalars(select(Building).order_by(Building.id.asc()))
    items = list(result.all())
    return [BuildingOut.model_validate(item, from_attributes=True) for item in items]


@router.get(
    "/{building_id}/organizations",
    response_model=list[OrganizationOut],
    summary="List organizations located in a specific building",
    description="Returns all organizations registered in the specified building.",
    responses={**AUTH_ERROR_RESPONSE, **BUILDING_NOT_FOUND_RESPONSE},
)
async def list_building_organizations(
    _: ApiKeyDep,
    building_id: int,
    db: AsyncSession = Depends(get_db),
) -> list[OrganizationOut]:
    building = await db.get(Building, building_id)
    if not building:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Building with id={building_id} was not found",
        )
    organizations = await list_organizations_by_building(db, building_id)
    return organizations_to_schema(organizations)
