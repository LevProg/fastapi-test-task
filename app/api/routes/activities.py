from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import ApiKeyDep
from app.db.session import get_db
from app.schemas.activity import ActivityOut, ActivityTreeOut
from app.schemas.organization import OrganizationOut
from app.services.activity_service import (
    get_activity_or_none,
    get_descendant_activity_ids,
    list_activities_stmt,
)
from app.services.organization_service import list_organizations_by_activity_ids, organizations_to_schema

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get("/", response_model=list[ActivityOut], summary="List all activities")
def list_activities(
    _: ApiKeyDep,
    db: Session = Depends(get_db),
) -> list[ActivityOut]:
    items = db.scalars(list_activities_stmt()).all()
    return [ActivityOut.model_validate(item, from_attributes=True) for item in items]


@router.get("/tree", response_model=list[ActivityTreeOut], summary="Get activity tree")
def get_activity_tree(
    _: ApiKeyDep,
    db: Session = Depends(get_db),
) -> list[ActivityTreeOut]:
    items = list(db.scalars(list_activities_stmt()).all())
    nodes = {
        activity.id: ActivityTreeOut(
            id=activity.id,
            name=activity.name,
            level=activity.level,
            parent_id=activity.parent_id,
            children=[],
        )
        for activity in items
    }

    roots: list[ActivityTreeOut] = []
    for activity in items:
        node = nodes[activity.id]
        if activity.parent_id is None:
            roots.append(node)
            continue
        parent = nodes.get(activity.parent_id)
        if parent:
            parent.children.append(node)
    return roots


@router.get(
    "/{activity_id}/organizations",
    response_model=list[OrganizationOut],
    summary="List organizations by activity",
)
def list_activity_organizations(
    _: ApiKeyDep,
    activity_id: int,
    include_descendants: bool = Query(default=False),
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
