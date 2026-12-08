from datetime import datetime, timedelta

from .broker import FipaBroker
from .models import (
    AccessAttempt, Attendance, Course, EquipmentState, FipaAclMessage,
    Occupancy, Seat, Student,
)

class A1AccessControl:
    def __init__(self, broker: FipaBroker, room_id: str, door_callback=None) -> None:
        self.broker = broker
        self.room_id = room_id
        self.door_callback = door_callback or (lambda action: None)
        self.attempts: list[AccessAttempt] = []
        self.occupancy = Occupancy(room_id)
        broker.subscribe("occupancy", "A1", self._on_occupancy)

    def access(self, student: Student, courses: list[Course], enrolled_ids: set[str], now: datetime) -> bool:
        active = next((c for c in courses if c.start <= now <= c.end), None)
        authorized = active is not None and active.id in enrolled_ids

        if authorized:
            self.door_callback("open_external")
            result, reason = "authorized", "student_enrolled"
        else:
            self.door_callback("keep_closed_external")
            result, reason = "denied", "student_not_enrolled" if active else "no_active_course"

        self.attempts.append(AccessAttempt(student.id, active.id if active else None, now, result, reason))
        if authorized:
            self.broker.send(FipaAclMessage(
                "inform", "A1", "A2",
                {"evento": "acceso_autorizado", "id_estudiante": student.id,
                 "id_curso": active.id, "fecha_hora": now.isoformat()},
                "asistencia-001",
            ))
        return authorized

    def _on_occupancy(self, message: FipaAclMessage) -> None:
        content = message.content
        count = int(content["people_count"])
        self.occupancy = Occupancy(self.room_id, content["state"], count,
                                   datetime.fromisoformat(content["timestamp"]), int(content.get("version", 0)))
        if count == 0:
            self.door_callback("secure_external_keep_inside_exit")

class A2Attendance:
    def __init__(self, broker: FipaBroker, room_id: str, seats: list[str]) -> None:
        self.broker = broker
        self.room_id = room_id
        self.seats = {seat_id: Seat(seat_id) for seat_id in seats}
        self.attendance: dict[str, Attendance] = {}
        self.occupancy = Occupancy(room_id, timestamp=datetime.now())

    def handle_authorized_entry(self, message: FipaAclMessage) -> str:
        content = message.content
        student_id = content["id_estudiante"]
        if student_id in self.attendance:
            return self.attendance[student_id].seat_id

        available = next((seat for seat in self.seats.values() if seat.occupied_by is None), None)
        if available is None:
            raise RuntimeError("no_seats_available")

        entry_time = datetime.fromisoformat(content["fecha_hora"])
        available.occupied_by = student_id
        record = Attendance(student_id, content["id_curso"], available.id, entry_time)
        self.attendance[student_id] = record
        self._publish_occupancy(entry_time)
        return available.id

    def register_exit(self, student_id: str, now: datetime) -> None:
        record = self.attendance.pop(student_id, None)
        if record is None:
            return
        record.exit_time = now
        seat = self.seats[record.seat_id]
        seat.occupied_by = None
        self._publish_occupancy(now)

    def update_from_camera(self, occupied_seat_ids: set[str], now: datetime) -> None:
        for seat_id, seat in self.seats.items():
            seat.occupied_by = next((sid for sid, record in self.attendance.items()
                                     if record.seat_id == seat_id), None)
            if seat_id not in occupied_seat_ids:
                seat.occupied_by = None
        occupants = len(occupied_seat_ids)
        for student_id in list(self.attendance):
            record = self.attendance[student_id]
            if record.seat_id not in occupied_seat_ids:
                record.exit_time = now
                del self.attendance[student_id]
        self._publish_occupancy(now, people_count_override=occupants)

    def _publish_occupancy(self, now: datetime, people_count_override: int | None = None) -> None:
        count = len(self.attendance) if people_count_override is None else people_count_override
        previous_count = self.occupancy.people_count
        if count == previous_count:
            return
        self.occupancy = Occupancy(self.room_id, "occupied" if count else "empty", count, now,
                                   self.occupancy.version + 1)
        content = {"type": "room_occupancy_changed", "room_id": self.room_id,
                   "state": self.occupancy.state, "people_count": count,
                   "timestamp": now.isoformat(), "version": self.occupancy.version}
        self.broker.publish("occupancy", FipaAclMessage(
            "inform", "A2", "A1_and_A3", content, "ocupacion-sala",
        ))

class A3EquipmentControl:
    def __init__(self, broker: FipaBroker, room_id: str) -> None:
        self.room_id = room_id
        self.state = EquipmentState()
        broker.subscribe("occupancy", "A3", self._on_occupancy)
        self.failures: list[dict] = []

    def _on_occupancy(self, message: FipaAclMessage) -> None:
        content = message.content
        count = int(content["people_count"])
        if count > 0:
            self._set_state("on")
        else:
            self._set_state("off")

    def apply_schedule(self, active_course: Course | None, occupancy: Occupancy) -> None:
        if active_course is not None or occupancy.people_count > 0:
            self._set_state("on")
        else:
            self._set_state("off")

    def _set_state(self, state: str) -> None:
        self.state = EquipmentState(state, state, state)

    def simulate_equipment_failure(self, equipment: str) -> dict:
        failure = {"equipment": equipment, "performative": "failure",
                   "reason": "device_not_responding", "timestamp": datetime.now().isoformat()}
        self.failures.append(failure)
        return failure
