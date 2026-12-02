from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.prediction import PredictionCreate
from app.services.ml_service import run_prediction
from app.repositories import prediction_repository


def _to_out(row):
    u = getattr(row, "user", None)
    user_email = getattr(u, "email", None) if u else None
    user_name = None
    if u is not None:
        user_name = getattr(u, "full_name", None) or getattr(u, "email", None)

    return {
        "id": row.id,
        "user_id": row.user_id,
        "user_email": user_email,
        "user_name": user_name,
        "latitude": row.latitude,
        "longitude": row.longitude,
        "water_potential": row.water_potential,
        "potential": row.water_potential,
        "expected_depth": row.expected_depth,
        "depth": row.expected_depth,
        "formation": row.formation,
        "rock_type": row.rock_type,
        "aquifer_potential": row.aquifer_potential,
        "expected_yield": row.expected_yield,
        "water_quality": row.water_quality,
        "ph_range": row.ph_range,
        "salinity": row.salinity,
        "confidence": row.confidence,
        "recommendation": row.recommendation,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


def create_prediction(db: Session, user: User, body: PredictionCreate):
    payload = body.model_dump() if hasattr(body, "model_dump") else body.dict()
    ml_result = run_prediction(payload)

    lat = payload.get("latitude")
    lng = payload.get("longitude")
    if lat is None:
        lat = 0.0
    if lng is None:
        lng = 0.0

    ph_val = ml_result.get("ph")
    ph_range = str(ph_val) if ph_val is not None else "—"

    depth = ml_result.get("expected_depth") or ml_result.get("depth") or "—"
    if not isinstance(depth, str):
        depth = str(depth)

    formation = str(ml_result.get("formation") or "—")

    record = {
        "latitude": float(lat),
        "longitude": float(lng),
        "resistivity": payload.get("resistivity"),
        "rock_type": payload.get("rock_type") or ml_result.get("rock_type"),
        "elevation": payload.get("elevation"),
        "rainfall": payload.get("rainfall"),
        "water_potential": str(
            ml_result.get("water_potential") or ml_result.get("potential") or "UNKNOWN"
        ),
        "expected_depth": depth,
        "formation": formation,
        "aquifer_potential": str(ml_result.get("aquifer_potential") or "—"),
        "expected_yield": str(ml_result.get("expected_yield") or "—"),
        "water_quality": str(ml_result.get("water_quality") or "—"),
        "ph_range": ph_range,
        "salinity": str(ml_result.get("salinity") or "—"),
        "confidence": int(ml_result.get("confidence") or 70),
        "recommendation": str(
            ml_result.get("recommendation") or "See assessment details"
        ),
        "model_version": "v1",
    }

    row = prediction_repository.create(db, user.id, record)

    return {
        **ml_result,
        "id": row.id,
        "latitude": row.latitude,
        "longitude": row.longitude,
        "region": payload.get("region"),
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "water_potential": row.water_potential,
        "expected_depth": row.expected_depth,
        "formation": row.formation,
        "confidence": row.confidence,
    }


def list_predictions(db: Session, user: User, skip: int = 0, limit: int = 50):
    role = (getattr(user, "role", None) or "user").lower()
    if role in ("super_admin", "admin"):
        rows = prediction_repository.list_all(db, skip=skip, limit=limit)
    else:
        rows = prediction_repository.list_by_user(db, user.id, skip=skip, limit=limit)
    return [_to_out(r) for r in rows]


def get_prediction(db: Session, user: User, prediction_id: int):
    row = prediction_repository.get_by_id(db, prediction_id)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Prediction not found"
        )
    role = (getattr(user, "role", None) or "user").lower()
    if role not in ("super_admin", "admin") and row.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed"
        )
    return _to_out(row)