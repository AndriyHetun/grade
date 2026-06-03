from enum import Enum


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    HR_OFFICER = "HR_OFFICER"
    COMMANDER = "COMMANDER"
    VIEWER = "VIEWER"


class UnitType(str, Enum):
    """Тип підрозділу — визначає роль у дворівневій ієрархії
    (постійний склад / курсантський склад)."""
    INSTITUTE = "INSTITUTE"
    COMMAND = "COMMAND"
    FACULTY = "FACULTY"
    DEPARTMENT = "DEPARTMENT"
    COURSE = "COURSE"
    GROUP = "GROUP"
    BATTALION = "BATTALION"


class PersonnelCategory(str, Enum):
    PERMANENT = "PERMANENT"
    CADET = "CADET"


class PersonnelStatus(str, Enum):
    ACTIVE = "ACTIVE"
    ON_LEAVE = "ON_LEAVE"
    DETACHED = "DETACHED"
    SICK = "SICK"


class AbsenceType(str, Enum):
    LEAVE = "LEAVE"
    DETACHMENT = "DETACHMENT"
    SICK_LEAVE = "SICK_LEAVE"
    OTHER = "OTHER"


class EventType(str, Enum):
    HIRED = "HIRED"
    TRANSFERRED = "TRANSFERRED"
    PROMOTED = "PROMOTED"
    DISMISSED = "DISMISSED"
    CONTRACT = "CONTRACT"
    ABSENCE = "ABSENCE"
    NOTE = "NOTE"


class ContractType(str, Enum):
    CONSCRIPT = "CONSCRIPT"
    CONTRACT_1 = "CONTRACT_1"
    CONTRACT_3 = "CONTRACT_3"
    OFFICER = "OFFICER"
    INDEFINITE = "INDEFINITE"


class MilitaryRank(str, Enum):
    # Члени впорядковані від нижчого звання до вищого — це задає
    # природний порядок сортування PG-enum за полем rank.
    # Рядовий склад
    RECRUIT = "Рекрут"
    SOLDIER = "Солдат"
    SENIOR_SOLDIER = "Старший солдат"
    # Сержантський і старшинський склад (реформа 2020)
    JUNIOR_SERGEANT = "Молодший сержант"
    SERGEANT = "Сержант"
    SENIOR_SERGEANT = "Старший сержант"
    CHIEF_SERGEANT = "Головний сержант"
    STAFF_SERGEANT = "Штаб-сержант"
    MASTER_SERGEANT = "Майстер-сержант"
    SENIOR_MASTER_SERGEANT = "Старший майстер-сержант"
    CHIEF_MASTER_SERGEANT = "Головний майстер-сержант"
    # Молодший офіцерський склад
    JUNIOR_LIEUTENANT = "Молодший лейтенант"
    LIEUTENANT = "Лейтенант"
    SENIOR_LIEUTENANT = "Старший лейтенант"
    CAPTAIN = "Капітан"
    # Старший офіцерський склад
    MAJOR = "Майор"
    LT_COLONEL = "Підполковник"
    COLONEL = "Полковник"
    # Вищий офіцерський склад
    BRIGADIER_GENERAL = "Бригадний генерал"
    MAJOR_GENERAL = "Генерал-майор"
    LIEUTENANT_GENERAL = "Генерал-лейтенант"
    GENERAL = "Генерал"


# Скорочення військових звань для друкованих звітів (за традиційним вжитком ЗСУ).
RANK_ABBR: dict[str, str] = {
    MilitaryRank.RECRUIT.value: "рекр.",
    MilitaryRank.SOLDIER.value: "солд.",
    MilitaryRank.SENIOR_SOLDIER.value: "ст. солд.",
    MilitaryRank.JUNIOR_SERGEANT.value: "мол. с-т",
    MilitaryRank.SERGEANT.value: "с-т",
    MilitaryRank.SENIOR_SERGEANT.value: "ст. с-т",
    MilitaryRank.CHIEF_SERGEANT.value: "гол. с-т",
    MilitaryRank.STAFF_SERGEANT.value: "штаб-с-т",
    MilitaryRank.MASTER_SERGEANT.value: "майст.-с-т",
    MilitaryRank.SENIOR_MASTER_SERGEANT.value: "ст. майст.-с-т",
    MilitaryRank.CHIEF_MASTER_SERGEANT.value: "гол. майст.-с-т",
    MilitaryRank.JUNIOR_LIEUTENANT.value: "мол. л-т",
    MilitaryRank.LIEUTENANT.value: "л-т",
    MilitaryRank.SENIOR_LIEUTENANT.value: "ст. л-т",
    MilitaryRank.CAPTAIN.value: "кап.",
    MilitaryRank.MAJOR.value: "м-р",
    MilitaryRank.LT_COLONEL.value: "підполк.",
    MilitaryRank.COLONEL.value: "полк.",
    MilitaryRank.BRIGADIER_GENERAL.value: "бриг. ген.",
    MilitaryRank.MAJOR_GENERAL.value: "ген.-м-р",
    MilitaryRank.LIEUTENANT_GENERAL.value: "ген.-л-т",
    MilitaryRank.GENERAL.value: "ген.",
}


def rank_abbr(value: str | None) -> str:
    """Повернути скорочення звання для звіту; невідомі значення повертає як є."""
    if not value:
        return "—"
    return RANK_ABBR.get(value, value)


# Українські підписи статусів/типів для друкованих звітів.
STATUS_LABEL: dict[str, str] = {
    PersonnelStatus.ACTIVE.value: "В наявності",
    PersonnelStatus.ON_LEAVE.value: "У відпустці",
    PersonnelStatus.DETACHED.value: "У відрядженні",
    PersonnelStatus.SICK.value: "На лікуванні",
}

ABSENCE_TYPE_LABEL: dict[str, str] = {
    AbsenceType.LEAVE.value: "Відпустка",
    AbsenceType.DETACHMENT.value: "Відрядження",
    AbsenceType.SICK_LEAVE.value: "Лікарняний",
    AbsenceType.OTHER.value: "Інше",
}

CONTRACT_TYPE_LABEL: dict[str, str] = {
    ContractType.CONSCRIPT.value: "Строкова служба",
    ContractType.CONTRACT_1.value: "Контракт (1 рік)",
    ContractType.CONTRACT_3.value: "Контракт (3 роки)",
    ContractType.OFFICER.value: "Офіцерський контракт",
    ContractType.INDEFINITE.value: "Безстроковий",
}


def status_label(value: str | None) -> str:
    """Український підпис статусу для звіту; невідомі значення повертає як є."""
    if not value:
        return "—"
    return STATUS_LABEL.get(value, value)


def absence_type_label(value: str | None) -> str:
    """Український підпис типу відсутності для звіту."""
    if not value:
        return "—"
    return ABSENCE_TYPE_LABEL.get(value, value)


def contract_type_label(value: str | None) -> str:
    """Український підпис типу контракту для звіту."""
    if not value:
        return "—"
    return CONTRACT_TYPE_LABEL.get(value, value)


class ClearanceLevel(str, Enum):
    NONE = "Немає"
    CONFIDENTIAL = "Таємно"
    SECRET = "Цілком таємно"
    TOP_SECRET = "Особливої важливості"


ABSENCE_TYPE_TO_STATUS = {
    AbsenceType.LEAVE: PersonnelStatus.ON_LEAVE,
    AbsenceType.DETACHMENT: PersonnelStatus.DETACHED,
    AbsenceType.SICK_LEAVE: PersonnelStatus.SICK,
    AbsenceType.OTHER: PersonnelStatus.ACTIVE,
}
