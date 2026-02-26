from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.activity import Activity


def get_activity_or_none(db: Session, activity_id: int) -> Activity | None:
    return db.get(Activity, activity_id)


def get_descendant_activity_ids(db: Session, root_activity: Activity, max_depth: int = 3) -> list[int]:
    """Collect descendants up to max_depth according to activity.level."""
    collected: set[int] = {root_activity.id}
    frontier: list[int] = [root_activity.id]
    current_level = root_activity.level

    while frontier and current_level < max_depth:
        children_ids = list(
            db.scalars(select(Activity.id).where(Activity.parent_id.in_(frontier))).all()
        )
        if not children_ids:
            break
        collected.update(children_ids)
        frontier = children_ids
        current_level += 1

    return sorted(collected)


def list_activities_stmt() -> Select[tuple[Activity]]:
    return select(Activity).order_by(Activity.level.asc(), Activity.name.asc())
