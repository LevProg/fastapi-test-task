from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import ApiKeyDep
from app.db.session import get_db
from app.schemas.organization import OrganizationOut
from app.services.activity_service import get_activity_or_none, get_descendant_activity_ids
from app.services.organization_service import (
    get_organization_or_none,
    list_organizations_by_activity_ids,
    list_organizations_by_name,
    list_organizations_in_radius,
    list_organizations_in_rectangle,
    organizations_to_schema,
    to_organization_out,
)

router = APIRouter(prefix="/organizations", tags=["organizations"])

AUTH_ERROR_RESPONSE = {401: {"description": "Missing or invalid X-API-Key header."}}
ACTIVITY_NOT_FOUND_RESPONSE = {404: {"description": "Activity was not found."}}
ORGANIZATION_NOT_FOUND_RESPONSE = {404: {"description": "Organization was not found."}}
VALIDATION_ERROR_RESPONSE = {422: {"description": "Validation error in query parameters."}}
RECTANGLE_ERROR_RESPONSE = {
    422: {"description": "Validation error or invalid rectangle bounds (min must be <= max)."}
}


@router.get(
    "/search/by-name",
    response_model=list[OrganizationOut],
    summary="Search organizations by name",
    description=(
        "Returns organizations whose names contain the provided substring. "
        "Search is case-insensitive."
    ),
    responses={**AUTH_ERROR_RESPONSE, **VALIDATION_ERROR_RESPONSE},
)
async def search_organizations_by_name(
    _: ApiKeyDep,
    name: Annotated[str, Query(min_length=1, description="Part of the organization name to search for.")],
    db: AsyncSession = Depends(get_db),
) -> list[OrganizationOut]:
    organizations = await list_organizations_by_name(db, name.strip())
    return organizations_to_schema(organizations)


@router.get(
    "/search/by-activity/{activity_id}",
    response_model=list[OrganizationOut],
    summary="Search organizations by activity (optionally with descendants)",
    description=(
        "Returns organizations assigned to the specified activity. "
        "When include_descendants=true, organizations from nested child activities are included."
    ),
    responses={**AUTH_ERROR_RESPONSE, **ACTIVITY_NOT_FOUND_RESPONSE},
)
async def search_organizations_by_activity(
    _: ApiKeyDep,
    activity_id: int,
    include_descendants: bool = Query(
        default=True,
        description="Include organizations from descendant activities in the activity tree.",
    ),
    db: AsyncSession = Depends(get_db),
) -> list[OrganizationOut]:
    activity = await get_activity_or_none(db, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity with id={activity_id} was not found",
        )
    activity_ids = [activity.id]
    if include_descendants:
        activity_ids = await get_descendant_activity_ids(db, activity)
    organizations = await list_organizations_by_activity_ids(db, activity_ids)
    return organizations_to_schema(organizations)


@router.get(
    "/search/radius",
    response_model=list[OrganizationOut],
    summary="Search organizations by radius from a point",
    description=(
        "Returns organizations located in buildings that fall within the specified radius "
        "from the provided latitude and longitude."
    ),
    responses={**AUTH_ERROR_RESPONSE, **VALIDATION_ERROR_RESPONSE},
)
async def search_organizations_in_radius(
    _: ApiKeyDep,
    latitude: float = Query(..., ge=-90.0, le=90.0, description="Center point latitude."),
    longitude: float = Query(..., ge=-180.0, le=180.0, description="Center point longitude."),
    radius_km: float = Query(..., gt=0.0, description="Search radius in kilometers."),
    db: AsyncSession = Depends(get_db),
) -> list[OrganizationOut]:
    organizations = await list_organizations_in_radius(db, latitude, longitude, radius_km)
    return organizations_to_schema(organizations)


@router.get(
    "/search/rectangle",
    response_model=list[OrganizationOut],
    summary="Search organizations by rectangular area",
    description=(
        "Returns organizations located in buildings that fall inside the specified "
        "bounding box."
    ),
    responses={**AUTH_ERROR_RESPONSE, **RECTANGLE_ERROR_RESPONSE},
)
async def search_organizations_in_rectangle(
    _: ApiKeyDep,
    min_lat: float = Query(..., ge=-90.0, le=90.0, description="Minimum latitude."),
    max_lat: float = Query(..., ge=-90.0, le=90.0, description="Maximum latitude."),
    min_lon: float = Query(..., ge=-180.0, le=180.0, description="Minimum longitude."),
    max_lon: float = Query(..., ge=-180.0, le=180.0, description="Maximum longitude."),
    db: AsyncSession = Depends(get_db),
) -> list[OrganizationOut]:
    if min_lat > max_lat or min_lon > max_lon:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid rectangle bounds: min values must be <= max values",
        )
    organizations = await list_organizations_in_rectangle(db, min_lat, max_lat, min_lon, max_lon)
    return organizations_to_schema(organizations)


@router.get(
    "/{organization_id}",
    response_model=OrganizationOut,
    summary="Get organization by id",
    description="Returns the full organization card including phones, building and activities.",
    responses={**AUTH_ERROR_RESPONSE, **ORGANIZATION_NOT_FOUND_RESPONSE},
)
async def get_organization(
    _: ApiKeyDep,
    organization_id: int,
    db: AsyncSession = Depends(get_db),
) -> OrganizationOut:
    organization = await get_organization_or_none(db, organization_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with id={organization_id} was not found",
        )
    return to_organization_out(organization)
