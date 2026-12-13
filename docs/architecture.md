# Архитектура приложения «Гора» — интерфейсы модулей

Общие типы: `Point` = `{lat, lon, alt_m, speed_ms, time}`; `track` = список `Point`.
Экраны (`ui`) вызывают модули и передают данные между ними.

## gps_tracker.py

Работа с GPS: запуск и остановка записи, позиция, высота.

```python
def start_tracking(): ...  
def stop_tracking(): ... 
def get_position(): ...  
def get_altitude(): ...  
```

## track_storage.py

Локальное хранение треков (работает без интернета).

```python
def save_track(track, name=None): ...  
def load_track(track_id): ...  
def list_tracks(): ...  
```

## analytics.py

Расчёт статистики по треку.

```python
def track_stats(track): ... 
```

## map_view.py

Отображение маршрута на карте.

```python
def show_route(track, map_widget): ... 
```

## api_client.py

Единая точка обращения к серверу «Гора».

```python
def get(endpoint, params=None): ... 
def post(endpoint, data): ...  
```

## places.py

Склоны и отели.

```python
def search_slopes(query, difficulty=None, region=None): ... 
def find_hotels(slope_id, max_price=None, max_distance_km=None): ... 
```

## coaches.py

Поиск тренеров и запись на занятие.

```python
def search_coaches(slope_id=None, specialization=None): ...
def book_lesson(coach_id, slot): ... 
```

## shop.py

Каталог горнолыжного оборудования.

```python
def get_catalog(category=None): ...  
def get_categories(): ...  
```

## Таблица трассируемости

| US | Требование | Модуль | Функция |
|---|---|---|---|
| US-1 | Запуск и остановка GPS-трекинга | gps_tracker | `start_tracking(), stop_tracking(), get_position()` |
| US-1 | Сохранение записанного трека | track_storage | `save_track(track, name)` |
| US-2 | Высота над уровнем моря | gps_tracker | `get_altitude()` |
| US-3 | Статистика спуска | analytics | `track_stats(track)` |
| US-3 | Чтение сохранённого трека | track_storage | `load_track(track_id), list_tracks()` |
| US-3 | Маршрут спуска на карте | map_view | `show_route(track, map_widget)` |
| US-4 | Поиск склонов с фильтрами | places | `search_slopes(query, difficulty, region)` |
| US-5 | Поиск отелей рядом со склоном | places | `find_hotels(slope_id, max_price, max_distance_km)` |
| US-6 | Поиск тренеров | coaches | `search_coaches(slope_id, specialization)` |
| US-6 | Запись на занятие | coaches | `book_lesson(coach_id, slot)` |
| US-7 | Каталог оборудования с фильтром | shop | `get_catalog(category), get_categories()` |
| US-4–US-7 | Обращение к серверу (служебный модуль) | api_client | `get(endpoint, params), post(endpoint, data)` |
