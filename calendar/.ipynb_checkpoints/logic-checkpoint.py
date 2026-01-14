from typing import List, Optional
from datetime import datetime

from model import Event
from db import EventDB

TITLE_LIMIT = 30
TEXT_LIMIT = 200
DATE_MASK = "%Y-%m-%d"

class DateFormatException(Exception):
    pass
    
def check_dates_mask(date: str) -> bool:
    try:
        dt = datetime.strptime(date, DATE_MASK)
    except ValueError:
        raise DateFormatException("date must be in YYYY-MM-DD format")
    if not (2000 <= dt.year <= 2099):
        raise DateFormatException("year must be between 2000 and 2099")
    return True

class LogicException(Exception):
    pass

class EventLogic:
    def __init__(self):
        self._event_db = EventDB()


    @staticmethod
    def _validate_event(event: Event):
        if event is None:
            raise LogicException("event is None")
        if event.title is None or len(event.title) > TITLE_LIMIT:
            raise LogicException(f"title lenght > MAX: {TITLE_LIMIT}")
        if event.text is None or len(event.text) > TEXT_LIMIT:
            raise LogicException(f"text lenght > MAX: {TEXT_LIMIT}")
        if event.date is None:
            raise LogicException("date is None")

        check_dates_mask(event.date)

    def create(self, event: Event) -> str:
        self._validate_event(event)
        existing = self._event_db.find_by_date(event.date)
        if existing is not None:
            raise LogicException("only one event per day is allowed")
        try:
            return self._event_db.create(event)
        except Exception as ex:
            raise LogicException(f"failed CREATE operation with: {ex}")

    def list(self) -> List[Event]:
        try:
            return self._event_db.list()
        except Exception as ex:
            raise LogicException(f"failed LIST operation with: {ex}")

    def read(self, event_id: str) -> Event:
        try:
            return self._event_db.read(event_id)
        except Exception as ex:
            raise LogicException(f"failed READ operation with: {ex}")

    def update(self, event_id: str, event: Event) -> None:
        self._validate_event(event)
        
        existing = self._event_db.find_by_date(event.date)
        if existing is not None and existing.event_id != event_id:
            raise LogicException("only one event per day is allowed")
            
        try:
            self._event_db.update(event_id, event)
            return None
        except Exception as ex:
            raise LogicException(f"failed UPDATE operation with: {ex}")

    def delete(self, event_id: str) -> None:
        try:
            self._event_db.delete(event_id)
            return None
        except Exception as ex:
            raise LogicException(f"failed DELETE operation with: {ex}")