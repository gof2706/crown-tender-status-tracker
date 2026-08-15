import datetime as dt

from pydantic import BaseModel, ConfigDict, Field

from app.models import TenderStatus


class TenderCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    budget: float = Field(gt=0)


class TenderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    budget: float
    status: TenderStatus
    created_at: dt.datetime


class TenderStatusUpdate(BaseModel):
    new_status: TenderStatus
    changed_by: str = Field(min_length=1, max_length=255)
    reason: str = Field(min_length=1)


class TenderStatusHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    old_status: TenderStatus | None
    new_status: TenderStatus
    changed_by: str
    reason: str
    changed_at: dt.datetime
