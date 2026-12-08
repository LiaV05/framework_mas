import argparse
from datetime import datetime, timedelta

from .models import Course, Student
from .system import SmartRoomSystem


def main() -> None:
    parser = argparse.ArgumentParser(description="Demo of the FC-MAS smart classroom")
    parser.add_argument("--student", default="est-123")
    args = parser.parse_args()

    now = datetime.now()
    system = SmartRoomSystem()
    course = Course("curso-45", "Sistemas Multiagente", now - timedelta(minutes=10), now + timedelta(minutes=50))

    seat = system.authorized_entry(Student(args.student, "Estudiante Demo"), [course], {"curso-45"}, now)
    print(f"Ingreso autorizado: puesto={seat}, ocupación={system.A2.occupancy.people_count}")
    print(f"Estado equipos: luces={system.A3.state.lights}, sonido={system.A3.state.sound}, pantalla={system.A3.state.screen}")

if __name__ == "__main__":
    main()
