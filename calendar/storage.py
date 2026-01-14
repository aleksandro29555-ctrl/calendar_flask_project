from typing import Dict, List, Optional

from model import Event

class StorageException(Exception):
    pass

class LocalStorage:
    def __init__(self):
        self._id_counter = 0
        self._by_id: Dict[str, Event] = {}   #для быстрого поиска события по айди
        self._by_date: Dict[str, str] = {}   #для быстрого поиска айди по дате ДАТА => Айди
    
    def create(self, event: Event):
        self._id_counter += 1
        event.event_id = str(self._id_counter)
        self._by_id[event.event_id] = event
        self._by_date[event.date] = event.event_id
        return event.event_id

    def list(self) -> List[Event]:
        return list(self._by_id.values())

    def read(self, event_id: str) -> Event:
        if event_id not in self._by_id:
            raise StorageException(f"{event_id} not found in storage")
        return self._by_id[event_id]

    def update(self, event_id: str, event: Event) -> None:
        if event_id not in self._by_id:
            raise StorageException(f"{event_id} not found in storage")
        
        # фиксируем id у нового объекта
        event.event_id = event_id
        old_event = self._by_id[event_id]

        # если меняется дата, чистим старый индекс
        if self._by_date.get(old_event.date) == event_id:
            self._by_date.pop(old_event.date)

        self._by_id[event_id] = event
        self._by_date[event.date] = event_id

    def delete(self, event_id: str) -> None:
        if event_id not in self._by_id:
            raise StorageException(f"{event_id} not found in storage")
        del_event = self._by_id.pop(event_id)
        if self._by_date.get(del_event.date) == event_id:
            self._by_date.pop(del_event.date)

    def find_by_date(self, event_date: str) -> Optional[Event]:
        event_id = self._by_date.get(event_date)
        return self._by_id.get(event_id) if event_id else None