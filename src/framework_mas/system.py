from datetime import datetime

from .agents import A1AccessControl, A2Attendance, A3EquipmentControl
from .broker import FipaBroker
from .models import Course, Student

class SmartRoomSystem:
    def __init__(self, room_id: str = "sala-101", seat_ids: tuple[str, ...] | None = None) -> None:
        self.room_id = room_id
        self.broker = FipaBroker()
        self.seat_ids = seat_ids or tuple(f"P{i}" for i in range(1, 16))
        self.door_actions: list[str] = []
        self.A1 = A1AccessControl(self.broker, room_id, self.door_actions.append)
        self.A2 = A2Attendance(self.broker, room_id, list(self.seat_ids))
        self.A3 = A3EquipmentControl(self.broker, room_id)

    def authorized_entry(self, student: Student, courses: list[Course], enrolled_course_ids: set[str], now: datetime) -> str | None:
        if not self.A1.access(student, courses, enrolled_course_ids, now):
            return None
        message = self.broker.history[-1]
        seat_id = self.A2.handle_authorized_entry(message)
        return seat_id

    def exit(self, student_id: str, now: datetime) -> None:
        self.A2.register_exit(student_id, now)

    def synchronize_camera(self, occupied_seat_ids: set[str], now: datetime) -> None:
        self.A2.update_from_camera(occupied_seat_ids, now)

    def apply_schedule(self, active_course: Course | None, now: datetime) -> None:
        occupancy = self.A2.occupancy
        self.A3.apply_schedule(active_course, occupancy)
