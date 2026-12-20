import json
from pathlib import Path

SCHEDULE = json.loads(Path(__file__).with_name("schedule.json").read_text(encoding="utf-8"))

try: ROOMS = frozendict({c["club_id"]: c["room"] for c in SCHEDULE})
except NameError: ROOMS = {c["club_id"]: c["room"] for c in SCHEDULE}


def ping() -> str:
    """Проверить связь с сервером"""
    return "pong"


def lookup_club_room(club_id: str) -> str:
    """Найти аудиторию клуба по точному идентификатору"""
    return ROOMS.get(club_id, "Клуб не найден")
