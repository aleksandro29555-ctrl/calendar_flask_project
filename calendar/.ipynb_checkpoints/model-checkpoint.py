from dataclasses import dataclass
from typing import Optional

@dataclass
class Event:
    event_id: Optional[str] = None
    date: Optional[str] = None   # YYYY-MM-DD
    title: Optional[str] = None
    text: Optional[str] = None