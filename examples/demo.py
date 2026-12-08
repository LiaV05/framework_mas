from datetime import datetime, timedelta

from framework_mas.models import Course, Student
from framework_mas.system import SmartRoomSystem

now = datetime.now()
system = SmartRoomSystem()
course = Course("curso-45", "Sistemas Multiagente", now - timedelta(minutes=10), now + timedelta(minutes=50))

seat = system.authorized_entry(
    Student("est-123", "Estudiante Demo"),
    [course],
    {"curso-45"},
    now,
)
print("Puesto asignado:", seat)
print("Ocupación:", system.A2.occupancy.people_count)
print("Puerta:", system.door_actions)
print("Equipos:", system.A3.state)

system.exit("est-123", now + timedelta(minutes=5))
print("Ocupación después de salir:", system.A2.occupancy.people_count)
