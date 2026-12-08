from datetime import datetime, timedelta

from framework_mas.models import Course, Student
from framework_mas.system import SmartRoomSystem

NOW = datetime(2026, 12, 8, 10, 0)

def course(active=True):
    delta = timedelta(minutes=30)
    return Course("curso-45", "MAS", NOW - (delta if active else timedelta(hours=2)), NOW + (delta if active else -timedelta(hours=1)))

def test_authorized_entry_registers_attendance_and_turns_on_equipment():
    system = SmartRoomSystem(seat_ids=("P1", "P2"))
    c = course()
    seat = system.authorized_entry(Student("est-123", "Ana"), [c], {c.id}, NOW)
    assert seat == "P1"
    assert system.A2.occupancy.people_count == 1
    assert system.A3.state.lights == "on"
    assert "est-123" in system.A2.attendance

def test_non_enrolled_student_is_denied():
    system = SmartRoomSystem()
    c = course()
    seat = system.authorized_entry(Student("est-999", "José"), [c], set(), NOW)
    assert seat is None
    assert system.A2.occupancy.people_count == 0
    assert system.A1.attempts[-1].result == "denied"

def test_exit_releases_seat_and_publishes_empty_state():
    system = SmartRoomSystem(seat_ids=("P1",))
    c = course()
    system.authorized_entry(Student("est-123", "Ana"), [c], {c.id}, NOW)
    system.exit("est-123", NOW + timedelta(minutes=1))
    assert "P1" not in [r.seat_id for r in system.A2.attendance.values()]
    assert system.A2.seats["P1"].occupied_by is None
    assert system.A2.occupancy.state == "empty"
    assert system.A3.state.lights == "off"

def test_camera_resynchronizes_occupancy():
    system = SmartRoomSystem(seat_ids=("P1", "P2"))
    c = course()
    system.authorized_entry(Student("est-123", "Ana"), [c], {c.id}, NOW)
    system.synchronize_camera(set(), NOW + timedelta(minutes=1))
    assert system.A2.occupancy.people_count == 0
    assert not system.A2.attendance

def test_duplicate_entry_does_not_duplicate_attendance():
    system = SmartRoomSystem(seat_ids=("P1", "P2"))
    c = course()
    first = system.authorized_entry(Student("est-123", "Ana"), [c], {c.id}, NOW)
    second = system.authorized_entry(Student("est-123", "Ana"), [c], {c.id}, NOW)
    assert first == second == "P1"
    assert len(system.A2.attendance) == 1

def test_equipment_failure_is_recorded():
    system = SmartRoomSystem()
    failure = system.A3.simulate_equipment_failure("screen")
    assert failure["performative"] == "failure"
    assert system.A3.failures[-1]["equipment"] == "screen"
