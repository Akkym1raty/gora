"""Модуль analytics: расчёт статистики по треку (US-3).

Интерфейс (docs/architecture.md, КТ3):
    track_stats(track) -> dict {max_speed_kmh, avg_speed_kmh,
                                elevation_drop_m, distance_km}

Point = {lat, lon, alt_m, speed_ms, time}. Скорость в треке хранится в м/с,
в статистике переводится в км/ч. Поле time — число секунд или datetime.
"""
from datetime import datetime
from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_KM = 6371.0
MS_TO_KMH = 3.6
REQUIRED_FIELDS = ("lat", "lon", "alt_m", "speed_ms", "time")


def _distance_km(p1, p2):
    """Расстояние между двумя точками по формуле гаверсинуса, км."""
    lat1, lon1 = radians(p1["lat"]), radians(p1["lon"])
    lat2, lon2 = radians(p2["lat"]), radians(p2["lon"])
    a = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


def _seconds(value):
    """Время точки в секундах: число или datetime."""
    if isinstance(value, datetime):
        return value.timestamp()
    return float(value)


def _validate(track):
    """Проверяет трек; при ошибке поднимает ValueError."""
    if track is None or len(track) < 2:
        raise ValueError("В треке должно быть минимум 2 точки")
    for i, point in enumerate(track):
        missing = [f for f in REQUIRED_FIELDS if f not in point]
        if missing:
            raise ValueError(f"В точке {i} нет полей: {', '.join(missing)}")


def track_stats(track):
    """Статистика спуска по треку.

    Возвращает dict:
        max_speed_kmh    — максимальная скорость, км/ч;
        avg_speed_kmh    — средняя скорость (дистанция / время), км/ч;
        elevation_drop_m — перепад высот (макс. высота - мин. высота), м;
        distance_km      — длина маршрута, км.

    ValueError — если точек меньше 2, у точки не хватает полей
    или время в треке не увеличивается.
    """
    _validate(track)

    distance = sum(_distance_km(a, b) for a, b in zip(track, track[1:]))
    elapsed_s = _seconds(track[-1]["time"]) - _seconds(track[0]["time"])
    if elapsed_s <= 0:
        raise ValueError("Время в треке должно увеличиваться")

    altitudes = [p["alt_m"] for p in track]
    return {
        "max_speed_kmh": max(p["speed_ms"] for p in track) * MS_TO_KMH,
        "avg_speed_kmh": distance / (elapsed_s / 3600),
        "elevation_drop_m": max(altitudes) - min(altitudes),
        "distance_km": distance,
    }
