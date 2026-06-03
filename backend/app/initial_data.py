"""Seed-дані для ВІТІ імені Героїв Крут.

Структура:
    ВВНЗ "ВІТІ" (INSTITUTE)
    ├── Командування інституту (COMMAND)
    ├── Факультет ... (FACULTY)
    │   ├── Каф NN (DEPARTMENT)        ← постійний склад (викладачі)
    │   ├── 1 курс (COURSE)            ← курсантський склад
    │   │   ├── Група ХХ-11 (GROUP)
    │   │   └── Група ХХ-12 (GROUP)
    │   └── ...
    └── Окремий батальйон ... (BATTALION)
"""

import random
import re
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import (
    AbsenceType,
    ClearanceLevel,
    ContractType,
    EventType,
    MilitaryRank,
    PersonnelCategory,
    PersonnelStatus,
    UnitType,
    UserRole,
)
from app.core.security import hash_password
from app.database import AsyncSessionLocal
from app.models.absence import Absence
from app.models.contract import Contract
from app.models.personnel import Personnel
from app.models.personnel_event import PersonnelEvent
from app.models.position import Position
from app.models.unit import Unit
from app.models.user import User


random.seed(2026)


LAST_NAMES_M = [
    "Іваненко", "Петренко", "Коваленко", "Шевченко", "Бондаренко", "Мельник",
    "Ткаченко", "Кравченко", "Олійник", "Шевчук", "Поліщук", "Бойко", "Гончар",
    "Лисенко", "Романенко", "Захарченко", "Литвин", "Гриценко", "Москаленко",
    "Савченко", "Руденко", "Сидоренко", "Левченко", "Карпенко", "Марченко",
    "Степаненко", "Тимошенко", "Філоненко", "Юрченко", "Янченко", "Безродний",
    "Дорошенко", "Кулик", "Лагода", "Нечипоренко", "Острий", "Прохоренко",
    "Сокол", "Тарасенко", "Удовиченко", "Фурман", "Хоменко", "Цимбал",
    "Чорний", "Швець", "Юрчишин", "Яремчук",
]

FIRST_NAMES_M = [
    "Олег", "Сергій", "Іван", "Микола", "Володимир", "Андрій", "Дмитро",
    "Юрій", "Олександр", "Михайло", "Віктор", "Богдан", "Тарас", "Назар",
    "Артем", "Роман", "Євген", "Максим", "Григорій", "Петро", "Василь",
    "Анатолій", "Леонід", "Степан", "Ярослав", "Денис", "Костянтин",
]

MIDDLE_NAMES_M = [
    "Петрович", "Іванович", "Васильович", "Олександрович", "Михайлович",
    "Сергійович", "Дмитрович", "Володимирович", "Миколайович", "Григорович",
    "Андрійович", "Юрійович", "Анатолійович", "Тарасович", "Богданович",
    "Романович", "Євгенійович", "Максимович", "Степанович",
]


def _person_name() -> tuple[str, str, str]:
    return (
        random.choice(LAST_NAMES_M),
        random.choice(FIRST_NAMES_M),
        random.choice(MIDDLE_NAMES_M),
    )


def _make_positions(unit_id: int, slots: list[tuple[str, MilitaryRank, MilitaryRank, int]]) -> list[Position]:
    return [
        Position(unit_id=unit_id, title=t, rank_min=rmin, rank_max=rmax, count=c)
        for (t, rmin, rmax, c) in slots
    ]


def _kafedra_slots() -> list[tuple[str, MilitaryRank, MilitaryRank, int]]:
    return [
        ("Начальник кафедри",            MilitaryRank.COLONEL,        MilitaryRank.COLONEL,    1),
        ("Заступник начальника кафедри", MilitaryRank.LT_COLONEL,     MilitaryRank.COLONEL,    1),
        ("Старший викладач",             MilitaryRank.LT_COLONEL,     MilitaryRank.COLONEL,    2),
        ("Викладач",                     MilitaryRank.CAPTAIN,        MilitaryRank.LT_COLONEL, 3),
        ("Лаборант",                     MilitaryRank.SOLDIER,        MilitaryRank.SENIOR_SERGEANT, 1),
    ]


def _faculty_slots() -> list[tuple[str, MilitaryRank, MilitaryRank, int]]:
    return [
        ("Начальник факультету",            MilitaryRank.COLONEL,    MilitaryRank.COLONEL,    1),
        ("Заступник начальника факультету", MilitaryRank.LT_COLONEL, MilitaryRank.COLONEL,    1),
    ]


def _admin_slots() -> list[tuple[str, MilitaryRank, MilitaryRank, int]]:
    return [
        ("Начальник інституту",            MilitaryRank.MAJOR_GENERAL, MilitaryRank.MAJOR_GENERAL, 1),
        ("Заступник начальника інституту", MilitaryRank.COLONEL,    MilitaryRank.COLONEL,    1),
        ("Начальник штабу інституту",      MilitaryRank.COLONEL,    MilitaryRank.COLONEL,    1),
        ("Офіцер кадрового органу",        MilitaryRank.CAPTAIN,    MilitaryRank.LT_COLONEL, 2),
    ]


def _bn_slots() -> list[tuple[str, MilitaryRank, MilitaryRank, int]]:
    return [
        ("Командир батальйону",        MilitaryRank.LT_COLONEL,        MilitaryRank.COLONEL,    1),
        ("Начальник штабу батальйону", MilitaryRank.MAJOR,             MilitaryRank.LT_COLONEL, 1),
        ("Командир роти",              MilitaryRank.CAPTAIN,           MilitaryRank.MAJOR,      2),
        ("Командир взводу",            MilitaryRank.LIEUTENANT,        MilitaryRank.CAPTAIN,    4),
        ("Старшина роти",              MilitaryRank.SENIOR_SERGEANT,   MilitaryRank.CHIEF_SERGEANT, 2),
        ("Військовослужбовець",        MilitaryRank.SOLDIER,           MilitaryRank.SERGEANT,   10),
    ]


def _group_slots(cadets_per_group: int) -> list[tuple[str, MilitaryRank, MilitaryRank, int]]:
    return [
        ("Курсант", MilitaryRank.SOLDIER, MilitaryRank.SERGEANT, cadets_per_group),
    ]


VOS_BY_PROFILE: dict[str, list[str]] = {
    "telecom":  ["121000", "122000", "122100", "123000"],
    "it":       ["531000", "531100", "532000", "541000"],
    "combat":   ["021000", "021100", "022000"],
    "ew":       ["961000", "961100", "961200"],
    "supply":   ["271000", "272000", "273000"],
    "admin":    ["999000"],
}


# Кожен факультет: профіль ВОС + код префіксу груп.
FACULTY_CFG = [
    ("Факультет телекомунікаційних систем", "ФТ",  "telecom",
        [("Кафедра телекомунікаційних систем",          "Каф 11"),
         ("Кафедра радіозв'язку",                       "Каф 12"),
         ("Кафедра транспортних мереж",                 "Каф 13")]),
    ("Факультет інформаційних технологій",  "ФІТ", "it",
        [("Кафедра кібербезпеки",                        "Каф 21"),
         ("Кафедра комп'ютерних інформаційних технологій", "Каф 22"),
         ("Кафедра математики та програмування",         "Каф 23")]),
    ("Факультет бойового застосування",     "ФБЗ", "combat",
        [("Кафедра систем управління",                   "Каф 31"),
         ("Кафедра тактики",                              "Каф 32")]),
    ("Факультет електромагнітного захисту", "ФЕЗ", "ew",
        [("Кафедра радіоелектронної боротьби",           "Каф 41"),
         ("Кафедра захисту інформації",                   "Каф 42")]),
]

COURSES_PER_FACULTY = 4         # 1-4 курс
GROUPS_PER_COURSE = 2
CADETS_PER_GROUP = 6            # ~6 курсантів × 8 груп × 4 фак = ~192


TYPE_LOGIN_PREFIX: dict[UnitType, str] = {
    UnitType.COMMAND: "command",
    UnitType.FACULTY: "faculty",
    UnitType.DEPARTMENT: "department",
    UnitType.COURSE: "course",
    UnitType.BATTALION: "battalion",
}


TRANSLIT = str.maketrans({
    "А": "A", "Б": "B", "В": "V", "Г": "H", "Ґ": "G", "Д": "D", "Е": "E",
    "Є": "Ye", "Ж": "Zh", "З": "Z", "И": "Y", "І": "I", "Ї": "Yi",
    "Й": "Y", "К": "K", "Л": "L", "М": "M", "Н": "N", "О": "O",
    "П": "P", "Р": "R", "С": "S", "Т": "T", "У": "U", "Ф": "F",
    "Х": "Kh", "Ц": "Ts", "Ч": "Ch", "Ш": "Sh", "Щ": "Shch",
    "Ь": "", "Ю": "Yu", "Я": "Ya",
    "а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d",
    "е": "e", "є": "ye", "ж": "zh", "з": "z", "и": "y", "і": "i",
    "ї": "yi", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ь": "", "ю": "yu", "я": "ya",
})


def _slug(value: str) -> str:
    slug = value.translate(TRANSLIT).lower()
    return re.sub(r"[^a-z0-9]+", "", slug)


def _unit_login(unit: Unit, units_by_id: dict[int, Unit]) -> str | None:
    prefix = TYPE_LOGIN_PREFIX.get(unit.unit_type)
    if prefix is None:
        return None

    code = _slug(unit.short_name or unit.name)
    if unit.unit_type == UnitType.COURSE and unit.parent_id:
        parent = units_by_id.get(unit.parent_id)
        parent_code = _slug(parent.short_name or parent.name) if parent else ""
        code = f"{parent_code}_{code}" if parent_code else code

    return f"{prefix}_{code}"


async def ensure_unit_commander_users(db: AsyncSession) -> None:
    """Create demo commander accounts for all commandable units."""
    units_res = await db.execute(select(Unit).order_by(Unit.id))
    units = list(units_res.scalars().all())
    if not units:
        return

    users_res = await db.execute(select(User.username))
    existing_usernames = set(users_res.scalars().all())
    units_by_id = {unit.id: unit for unit in units}
    password = hash_password("cmd123")
    new_users: list[User] = []

    for unit in units:
        username = _unit_login(unit, units_by_id)
        if username is None or username in existing_usernames:
            continue
        new_users.append(User(
            username=username,
            password=password,
            full_name=unit.commander_name or f"Начальник {unit.short_name or unit.name}",
            role=UserRole.COMMANDER,
            unit_id=unit.id,
        ))
        existing_usernames.add(username)

    if new_users:
        db.add_all(new_users)
        await db.flush()


async def ensure_general_user(db: AsyncSession) -> None:
    root_res = await db.execute(
        select(Unit).where(Unit.unit_type == UnitType.INSTITUTE).order_by(Unit.id).limit(1)
    )
    root = root_res.scalar_one_or_none()
    if root is None:
        return

    existing = await db.execute(select(User).where(User.username == "general"))
    user = existing.scalar_one_or_none()
    if user:
        if user.unit_id != root.id or user.role != UserRole.COMMANDER:
            user.unit_id = root.id
            user.role = UserRole.COMMANDER
        return

    db.add(User(
        username="general",
        password=hash_password("cmd123"),
        full_name=root.commander_name or "Начальник інституту",
        role=UserRole.COMMANDER,
        unit_id=root.id,
    ))
    await db.flush()


async def _seed(db: AsyncSession) -> None:
    if (await db.execute(select(User).limit(1))).scalar_one_or_none():
        await ensure_general_user(db)
        await ensure_unit_commander_users(db)
        await db.commit()
        return

    today = date.today()

    # ───── Units ─────
    root = Unit(name='ВВНЗ "ВІТІ імені Героїв Крут"', short_name="ВІТІ",
                unit_type=UnitType.INSTITUTE, staff_count=0,
                commander_name="Генерал-майор Кравченко В.В.")
    db.add(root)
    await db.flush()

    cmd_unit = Unit(name="Командування інституту", short_name="КІ",
                    parent_id=root.id, unit_type=UnitType.COMMAND,
                    staff_count=5, commander_name="Генерал-майор Кравченко В.В.")
    db.add(cmd_unit)

    obmz = Unit(name="Окремий батальйон матеріального забезпечення",
                short_name="ОБМЗ", parent_id=root.id, unit_type=UnitType.BATTALION,
                staff_count=20, commander_name="Підполковник Москаленко А.О.")
    db.add(obmz)
    await db.flush()

    # Фак / каф / курс / група
    faculties: list[Unit] = []
    kafedras: list[tuple[Unit, str]] = []     # (unit, profile)
    groups: list[tuple[Unit, str]] = []       # (unit, profile)

    for fac_num, (fac_name, fac_short, profile, kaf_list) in enumerate(FACULTY_CFG, start=1):
        fac = Unit(name=fac_name, short_name=fac_short, parent_id=root.id,
                   unit_type=UnitType.FACULTY, staff_count=2,
                   commander_name=f"Полковник {random.choice(LAST_NAMES_M)} {random.choice(FIRST_NAMES_M)[:1]}.{random.choice(MIDDLE_NAMES_M)[:1]}.")
        db.add(fac); faculties.append(fac)
        await db.flush()

        for kaf_name, kaf_short in kaf_list:
            kaf = Unit(name=kaf_name, short_name=kaf_short, parent_id=fac.id,
                       unit_type=UnitType.DEPARTMENT, staff_count=8,
                       commander_name=f"Полковник {random.choice(LAST_NAMES_M)} {random.choice(FIRST_NAMES_M)[:1]}.{random.choice(MIDDLE_NAMES_M)[:1]}.")
            db.add(kaf)
            kafedras.append((kaf, profile))
        await db.flush()

        for course_idx in range(1, COURSES_PER_FACULTY + 1):
            # Назва курсу = <номер факультету><номер курсу>, напр. факультет 2,
            # курс 1 → «21 курс» (аналогічно нумерації кафедр Каф 21, 22…).
            course = Unit(name=f"{fac_num}{course_idx} курс", short_name=f"{fac_num}{course_idx}к",
                          parent_id=fac.id, unit_type=UnitType.COURSE,
                          staff_count=0,
                          commander_name=f"Майор {random.choice(LAST_NAMES_M)} {random.choice(FIRST_NAMES_M)[:1]}.")
            db.add(course)
            await db.flush()

            for grp_idx in range(1, GROUPS_PER_COURSE + 1):
                grp_name = f"Група {fac_short}-{course_idx}{grp_idx}"
                grp = Unit(name=grp_name, short_name=f"{fac_short}-{course_idx}{grp_idx}",
                           parent_id=course.id, unit_type=UnitType.GROUP,
                           staff_count=CADETS_PER_GROUP,
                           commander_name=f"Старший лейтенант {random.choice(LAST_NAMES_M)}")
                db.add(grp)
                groups.append((grp, profile))
        await db.flush()

    # ───── Users ─────
    admin = User(username="admin", password=hash_password("admin123"),
                 full_name="Адміністратор системи", role=UserRole.ADMIN)
    hr = User(username="hr", password=hash_password("hr123"),
              full_name="Майор Коваленко І.В.", role=UserRole.HR_OFFICER)
    cmd_user = User(username="commander", password=hash_password("cmd123"),
                    full_name="Полковник Іваненко В.П.",
                    role=UserRole.COMMANDER, unit_id=faculties[1].id)
    viewer = User(username="viewer", password=hash_password("view123"),
                  full_name="Капітан Мельник С.П.", role=UserRole.VIEWER)
    db.add_all([admin, hr, cmd_user, viewer])
    await db.flush()
    await ensure_general_user(db)
    await ensure_unit_commander_users(db)

    # ───── Positions ─────
    positions_by_unit: dict[int, list[Position]] = {}

    pos_cmd = _make_positions(cmd_unit.id, _admin_slots())
    db.add_all(pos_cmd); positions_by_unit[cmd_unit.id] = pos_cmd

    for fac in faculties:
        pos = _make_positions(fac.id, _faculty_slots())
        db.add_all(pos); positions_by_unit[fac.id] = pos

    for kaf, _ in kafedras:
        pos = _make_positions(kaf.id, _kafedra_slots())
        db.add_all(pos); positions_by_unit[kaf.id] = pos

    for grp, _ in groups:
        pos = _make_positions(grp.id, _group_slots(CADETS_PER_GROUP))
        db.add_all(pos); positions_by_unit[grp.id] = pos

    pos_obmz = _make_positions(obmz.id, _bn_slots())
    db.add_all(pos_obmz); positions_by_unit[obmz.id] = pos_obmz

    await db.flush()

    # ───── Personnel ─────
    # unit_id -> (profile, category, fill_ratio)
    unit_meta: dict[int, tuple[str, PersonnelCategory]] = {}
    unit_meta[cmd_unit.id] = ("admin", PersonnelCategory.PERMANENT)
    unit_meta[obmz.id] = ("supply", PersonnelCategory.PERMANENT)
    for fac in faculties:
        # facultet leadership = permanent staff (technical profile guess)
        unit_meta[fac.id] = ("admin", PersonnelCategory.PERMANENT)
    for kaf, profile in kafedras:
        unit_meta[kaf.id] = (profile, PersonnelCategory.PERMANENT)
    for grp, profile in groups:
        unit_meta[grp.id] = (profile, PersonnelCategory.CADET)

    persons: list[Personnel] = []
    counter = 0

    for unit_id, pos_list in positions_by_unit.items():
        profile, category = unit_meta[unit_id]
        for pos in pos_list:
            fill_count = max(0, pos.count - (0 if pos.count <= 2 else random.randint(0, 2)))
            for _ in range(fill_count):
                counter += 1
                ln, fn, mn = _person_name()

                if category == PersonnelCategory.CADET:
                    rank = random.choice([
                        MilitaryRank.SOLDIER, MilitaryRank.SOLDIER,
                        MilitaryRank.JUNIOR_SERGEANT, MilitaryRank.SERGEANT,
                    ])
                    birth_year = 2003 + (counter % 5)
                    hire_year = 2022 + (counter % 4)
                    contract_type = random.choice([ContractType.CONSCRIPT, ContractType.CONTRACT_1])
                    education = "Курсант ВВНЗ ВІТІ"
                else:
                    rank = random.choice([pos.rank_min, pos.rank_max])
                    birth_year = 1975 + (counter % 25)
                    hire_year = 2005 + (counter % 18)
                    contract_type = random.choice(list(ContractType))
                    education = "Військовий інститут телекомунікацій та інформатизації"

                status = random.choices(
                    [PersonnelStatus.ACTIVE, PersonnelStatus.ON_LEAVE,
                     PersonnelStatus.DETACHED, PersonnelStatus.SICK],
                    weights=[80, 10, 6, 4],
                )[0]

                hire = date(hire_year, ((counter * 3) % 11) + 1, ((counter * 5) % 27) + 1)
                clearance = random.choices(
                    list(ClearanceLevel),
                    weights=[20 if category == PersonnelCategory.CADET else 5,
                             40, 30, 10 if category == PersonnelCategory.PERMANENT else 5],
                )[0]
                contract_days = random.choice([20, 25, 180, 300, 400, 600, 800])

                p = Personnel(
                    last_name=ln, first_name=fn, middle_name=mn,
                    birth_date=date(birth_year,
                                    ((counter * 7) % 12) + 1,
                                    ((counter * 11) % 27) + 1),
                    gender="Ч",
                    tax_number=f"{1_000_000_000 + counter * 17}",
                    address=f"м. Київ, вул. Військова, {counter}",
                    phone=f"+38050{counter * 13 % 10_000_000:07d}",
                    email=f"{ln.lower()}.{fn[:1].lower()}{counter}@viti.edu.ua",
                    emergency_contact=f"Контакт: +38063{counter * 17 % 10_000_000:07d}",
                    military_id=f"АК-{200_000 + counter}",
                    vos_code=random.choice(VOS_BY_PROFILE[profile]),
                    shpk_code=f"{pos.unit_id:03d}-{pos.id:03d}-{counter:03d}",
                    rank=rank,
                    unit_id=unit_id,
                    position_id=pos.id,
                    category=category,
                    clearance_level=clearance,
                    clearance_expires=today + timedelta(days=random.choice([15, 25, 365, 730])),
                    education=education,
                    graduation_year=hire.year - 1,
                    status=status,
                    contract_start=hire,
                    contract_end=today + timedelta(days=contract_days),
                    contract_type=contract_type,
                    hire_date=hire,
                )
                persons.append(p)
    db.add_all(persons)
    await db.flush()

    occupied_pos_ids = {p.position_id for p in persons if p.position_id}
    for pid in occupied_pos_ids:
        pos = await db.get(Position, pid)
        if pos:
            pos.is_occupied = True

    # ───── Contracts ─────
    for p in persons:
        db.add(Contract(
            personnel_id=p.id,
            contract_type=p.contract_type,
            start_date=p.contract_start,
            end_date=p.contract_end,
            order_number=f"№{p.id * 7}-к",
            is_current=True,
        ))

    # ───── Absences ─────
    for p in persons:
        if p.status == PersonnelStatus.ON_LEAVE:
            db.add(Absence(
                personnel_id=p.id, type=AbsenceType.LEAVE,
                start_date=today - timedelta(days=random.randint(0, 7)),
                end_date=today + timedelta(days=random.randint(7, 25)),
                reason="Чергова щорічна відпустка",
                order_number=f"№{p.id}-в",
                approved_by="Полковник Шевченко О.М.",
                created_by_id=hr.id,
            ))
        elif p.status == PersonnelStatus.DETACHED:
            db.add(Absence(
                personnel_id=p.id, type=AbsenceType.DETACHMENT,
                start_date=today - timedelta(days=random.randint(0, 5)),
                end_date=today + timedelta(days=random.randint(3, 14)),
                reason="Відрядження",
                order_number=f"№{p.id}-в",
                approved_by="Полковник Шевченко О.М.",
                created_by_id=hr.id,
            ))
        elif p.status == PersonnelStatus.SICK:
            db.add(Absence(
                personnel_id=p.id, type=AbsenceType.SICK_LEAVE,
                start_date=today - timedelta(days=random.randint(0, 5)),
                end_date=today + timedelta(days=random.randint(3, 10)),
                reason="Лікарняний",
                order_number=f"№{p.id}-в",
                approved_by="Полковник Шевченко О.М.",
                created_by_id=hr.id,
            ))

    # ───── HIRED events ─────
    for p in persons:
        db.add(PersonnelEvent(
            personnel_id=p.id,
            event_type=EventType.HIRED,
            description=f"Прийнято на службу: {p.rank.value} {p.last_name} {p.first_name}",
            event_date=p.hire_date,
            created_by_id=hr.id,
        ))

    await db.commit()


async def seed_initial_data() -> None:
    async with AsyncSessionLocal() as db:
        await _seed(db)
