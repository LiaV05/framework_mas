from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

@dataclass(frozen=True)
class Course:
    id: str
    name: str
    start: datetime
    end: datetime

@dataclass(frozen=True)
class Student:
    id: str
    name: str

@dataclass
class Occupancy:
    room_id: str
    state: str = "empty"
    people_count: int = 0
    timestamp: datetime | None = None
    version: int = 0

@dataclass
class AccessAttempt:
    student_id: str
    course_id: str | None
    timestamp: datetime
    result: str
    reason: str

@dataclass
class Seat:
    id: str
    occupied_by: str | None = None

@dataclass
class Attendance:
    student_id: str
    course_id: str
    seat_id: str
    entry_time: datetime
    exit_time: datetime | None = None

@dataclass
class EquipmentState:
    lights: str = "off"
    sound: str = "off"
    screen: str = "off"

@dataclass
class FipaAclMessage:
    performative: str
    sender: str
    receiver: str
    content: dict[str, Any]
    conversation_id: str
    language: str = "json"
    ontology: str = "sala_inteligente_v1"
    timestamp: datetime = field(default_factory=datetime.now)
