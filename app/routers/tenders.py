from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import (
    TenderCreate,
    TenderRead,
    TenderStatusHistoryRead,
    TenderStatusUpdate,
)
from app.status_machine import InvalidTransitionError

router = APIRouter(prefix="/tenders", tags=["tenders"])


@router.post("", response_model=TenderRead, status_code=201)
def create_tender(payload: TenderCreate, db: Session = Depends(get_db)):
    return crud.create_tender(db, payload)


@router.get("", response_model=list[TenderRead])
def list_tenders(db: Session = Depends(get_db)):
    return crud.list_tenders(db)


@router.get("/{tender_id}", response_model=TenderRead)
def get_tender(tender_id: int, db: Session = Depends(get_db)):
    tender = crud.get_tender(db, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Тендер не найден")
    return tender


@router.patch("/{tender_id}/status", response_model=TenderRead)
def update_tender_status(
    tender_id: int, payload: TenderStatusUpdate, db: Session = Depends(get_db)
):
    tender = crud.get_tender(db, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Тендер не найден")

    try:
        return crud.update_status(
            db, tender, payload.new_status, payload.changed_by, payload.reason
        )
    except InvalidTransitionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/{tender_id}/history", response_model=list[TenderStatusHistoryRead])
def get_tender_history(tender_id: int, db: Session = Depends(get_db)):
    tender = crud.get_tender(db, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Тендер не найден")
    return crud.get_history(db, tender_id)
