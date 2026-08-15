from sqlalchemy.orm import Session

from app.models import Tender, TenderStatus, TenderStatusHistory
from app.schemas import TenderCreate
from app.status_machine import validate_transition


def create_tender(db: Session, data: TenderCreate) -> Tender:
    tender = Tender(title=data.title, budget=data.budget, status=TenderStatus.DRAFT)
    db.add(tender)
    db.flush()

    # Создание тендера — тоже фиксируем как первую запись в истории (old_status=None),
    # чтобы история с самого начала была полной, а не "статус появился из ниоткуда".
    db.add(
        TenderStatusHistory(
            tender_id=tender.id,
            old_status=None,
            new_status=TenderStatus.DRAFT,
            changed_by="system",
            reason="Тендер создан",
        )
    )
    db.commit()
    db.refresh(tender)
    return tender


def get_tender(db: Session, tender_id: int) -> Tender | None:
    return db.get(Tender, tender_id)


def list_tenders(db: Session) -> list[Tender]:
    return list(db.query(Tender).order_by(Tender.id).all())


def update_status(
    db: Session, tender: Tender, new_status: TenderStatus, changed_by: str, reason: str
) -> Tender:
    validate_transition(tender.status, new_status)

    old_status = tender.status
    tender.status = new_status
    db.add(
        TenderStatusHistory(
            tender_id=tender.id,
            old_status=old_status,
            new_status=new_status,
            changed_by=changed_by,
            reason=reason,
        )
    )
    db.commit()
    db.refresh(tender)
    return tender


def get_history(db: Session, tender_id: int) -> list[TenderStatusHistory]:
    return (
        db.query(TenderStatusHistory)
        .filter(TenderStatusHistory.tender_id == tender_id)
        .order_by(TenderStatusHistory.changed_at)
        .all()
    )
