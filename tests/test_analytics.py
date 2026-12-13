"""Модульные тесты analytics.track_stats (pytest)."""
from datetime import datetime, timedelta

import pytest

from src.analytics import track_stats

# 0.01° широты вдоль меридиана = 0.01 * 6371 * pi / 180 = 1.11195 км
KM_PER_STEP = 1.11195


def make_point(lat, alt_m, speed_ms, time, lon=0.0):
    return {"lat": lat, "lon": lon, "alt_m": alt_m,
            "speed_ms": speed_ms, "time": time}


@pytest.fixture
def descent():
    """Тестовый спуск: 3 точки, шаг 0.01° широты, по 60 секунд."""
    return [
        make_point(0.00, 2000, 10, 0),
        make_point(0.01, 1900, 20, 60),
        make_point(0.02, 1800, 15, 120),
    ]


def test_track_stats_simple(descent):
    """Корректный случай: значения совпадают с ручным расчётом."""
    r = track_stats(descent)
    assert r["max_speed_kmh"] == pytest.approx(72.0)      # 20 м/с * 3.6
    assert r["elevation_drop_m"] == 200                   # 2000 - 1800
    assert r["distance_km"] == pytest.approx(2 * KM_PER_STEP, rel=1e-3)
    # 2.2239 км за 120 с = 0.0333 ч -> 66.717 км/ч
    assert r["avg_speed_kmh"] == pytest.approx(66.717, rel=1e-3)


def test_track_stats_too_short():
    """Ошибочный случай: меньше 2 точек -> ValueError."""
    with pytest.raises(ValueError):
        track_stats([make_point(0, 2000, 10, 0)])


def test_track_stats_empty_track():
    """Граничный случай: пустой трек -> ValueError."""
    with pytest.raises(ValueError):
        track_stats([])


def test_track_stats_two_points_is_minimum():
    """Граничный случай: ровно 2 точки — допустимый минимум."""
    r = track_stats([make_point(0.00, 1500, 5, 0),
                     make_point(0.01, 1400, 5, 30)])
    assert r["elevation_drop_m"] == 100
    assert r["distance_km"] == pytest.approx(KM_PER_STEP, rel=1e-3)


def test_track_stats_missing_field():
    """Ошибочный случай: в точке нет обязательного поля."""
    bad = [make_point(0, 2000, 10, 0), {"lat": 0.01, "lon": 0.0}]
    with pytest.raises(ValueError):
        track_stats(bad)


def test_track_stats_time_not_increasing():
    """Граничный случай: нулевое время между точками -> ValueError."""
    same_time = [make_point(0.00, 2000, 10, 5),
                 make_point(0.01, 1900, 10, 5)]
    with pytest.raises(ValueError):
        track_stats(same_time)


def test_track_stats_stationary_track():
    """Граничный случай: стоим на месте — дистанция и перепад равны 0."""
    r = track_stats([make_point(0.0, 1000, 0, 0),
                     make_point(0.0, 1000, 0, 10)])
    assert r["distance_km"] == 0
    assert r["avg_speed_kmh"] == 0
    assert r["elevation_drop_m"] == 0


def test_track_stats_datetime_time():
    """Время в формате datetime обрабатывается так же, как секунды."""
    t0 = datetime(2026, 1, 15, 10, 0, 0)
    r = track_stats([make_point(0.00, 2000, 10, t0),
                     make_point(0.01, 1900, 10, t0 + timedelta(seconds=60))])
    assert r["avg_speed_kmh"] == pytest.approx(66.717, rel=1e-3)
