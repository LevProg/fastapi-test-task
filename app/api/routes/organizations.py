from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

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


@router.get(
    "/search/by-name",
    response_model=list[OrganizationOut],
    summary="Search organizations by name",
)
def search_organizations_by_name(
    _: ApiKeyDep,
    name: Annotated[str, Query(min_length=1)],
    db: Session = Depends(get_db),
) -> list[OrganizationOut]:
    organizations = list_organizations_by_name(db, name.strip())
    return organizations_to_schema(organizations)


@router.get(
    "/search/by-activity/{activity_id}",
    response_model=list[OrganizationOut],
    summary="Search organizations by activity (optionally with descendants)",
)
def search_organizations_by_activity(
    _: ApiKeyDep,
    activity_id: int,
    include_descendants: bool = Query(default=True),
    db: Session = Depends(get_db),
) -> list[OrganizationOut]:
    activity = get_activity_or_none(db, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity with id={activity_id} was not found",
        )
    activity_ids = [activity.id]
    if include_descendants:
        activity_ids = get_descendant_activity_ids(db, activity)
    organizations = list_organizations_by_activity_ids(db, activity_ids)
    return organizations_to_schema(organizations)


@router.get(
    "/search/radius",
    response_model=list[OrganizationOut],
    summary="Search organizations by radius from a point",
)
def search_organizations_in_radius(
    _: ApiKeyDep,
    latitude: float = Query(..., ge=-90.0, le=90.0),
    longitude: float = Query(..., ge=-180.0, le=180.0),
    radius_km: float = Query(..., gt=0.0),
    db: Session = Depends(get_db),
) -> list[OrganizationOut]:
    organizations = list_organizations_in_radius(db, latitude, longitude, radius_km)
    return organizations_to_schema(organizations)


@router.get(
    "/search/rectangle",
    response_model=list[OrganizationOut],
    summary="Search organizations by rectangular area",
)
def search_organizations_in_rectangle(
    _: ApiKeyDep,
    min_lat: float = Query(..., ge=-90.0, le=90.0),
    max_lat: float = Query(..., ge=-90.0, le=90.0),
    min_lon: float = Query(..., ge=-180.0, le=180.0),
    max_lon: float = Query(..., ge=-180.0, le=180.0),
    db: Session = Depends(get_db),
) -> list[OrganizationOut]:
    if min_lat > max_lat or min_lon > max_lon:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid rectangle bounds: min values must be <= max values",
        )
    organizations = list_organizations_in_rectangle(db, min_lat, max_lat, min_lon, max_lon)
    return organizations_to_schema(organizations)


@router.get(
    "/{organization_id}",
    response_model=OrganizationOut,
    summary="Get organization by id",
)
def get_organization(
    _: ApiKeyDep,
    organization_id: int,
    db: Session = Depends(get_db),
) -> OrganizationOut:
    organization = get_organization_or_none(db, organization_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with id={organization_id} was not found",
        )
    return to_organization_out(organization)
