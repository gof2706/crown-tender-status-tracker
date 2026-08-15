"""
Разрешённые переходы статуса тендера.

Черновик -> Активен            (опубликовали, начались торги)
Активен  -> Выигран / Проигран (торги завершились)

Выигран и Проигран — терминальные статусы, из них переходов нет:
результат тендера, зафиксированный один раз, не должен переписываться,
это выглядело бы как подделка истории. Если статус проставили ошибочно —
это отдельная операционная задача (создание нового тендера/ручная коррекция
через админку с явным аудитом), а не "тихий" повторный переход в API.
"""

from app.models import TenderStatus

ALLOWED_TRANSITIONS: dict[TenderStatus, set[TenderStatus]] = {
    TenderStatus.DRAFT: {TenderStatus.ACTIVE},
    TenderStatus.ACTIVE: {TenderStatus.WON, TenderStatus.LOST},
    TenderStatus.WON: set(),
    TenderStatus.LOST: set(),
}


class InvalidTransitionError(Exception):
    def __init__(self, old_status: TenderStatus, new_status: TenderStatus):
        self.old_status = old_status
        self.new_status = new_status
        super().__init__(
            f"Переход из «{old_status.value}» в «{new_status.value}» не разрешён"
        )


def validate_transition(old_status: TenderStatus, new_status: TenderStatus) -> None:
    if new_status not in ALLOWED_TRANSITIONS.get(old_status, set()):
        raise InvalidTransitionError(old_status, new_status)
