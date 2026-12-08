# Diagramas UML

## Despliegue distribuido

```mermaid
flowchart LR
    CamaraPuerta[Cámara de la puerta] --> A1[A1 Control de acceso]
    Puerta[Cerradura y indicador] <-->|actuadores| A1
    RelojHorario[Curso y horario] --> A1

    A1 -->|FIPA-ACL inform| Broker[Broker FIPA-ACL]
    Broker -->|suscripción occupación| A1
    Broker -->|inform acceso| A2

    CamaraAula[Cámara del aula] --> A2[A2 Asistencia y puestos]
    Bases[SGDB matrícula/horario/asistencia] <--> A1
    Bases <--> A2

    A2 -->|publish ocupación| Broker
    Broker -->|inform ocupación| A3[A3 Control de equipos]

    A3 --> Luz[Luces]
    A3 --> Sonido[Sonido]
    A3 --> Pantalla[Pantalla]
```

## Secuencia de ingreso

```mermaid
sequenceDiagram
    participant E as Estudiante
    participant A1
    participant DB as SGDB
    participant A2
    participant Broker
    participant A3

    E->>A1: Presentarse en la puerta
    A1->>DB: Consultar curso y matrícula
    DB-->>A1: Estudiante matriculado
    A1->>A1: Registrar intento autorizado
    A1->>A1: Abrir cerradura
    A1->>A2: inform(acceso_autorizado)
    A2->>A2: Asignar puesto disponible
    A2-->>E: Informar puesto
    A2->>Broker: publish(room_occupancy_changed)
    Broker-->>A1: inform(ocupación)
    Broker-->>A3: inform(ocupación)
    A3->>A3: Encender equipos si corresponde
```

## Componentes

```mermaid
classDiagram
    class FipaBroker {
      +subscribe()
      +send()
      +publish()
    }
    class A1AccessControl {
      +access()
      +onOccupancy()
    }
    class A2Attendance {
      +handleAuthorizedEntry()
      +registerExit()
      +updateFromCamera()
      +publishOccupancy()
    }
    class A3EquipmentControl {
      +applySchedule()
      +simulateEquipmentFailure()
    }
    class SmartRoomSystem {
      +authorizedEntry()
      +exit()
      +synchronizeCamera()
    }

    SmartRoomSystem *-- A1AccessControl
    SmartRoomSystem *-- A2Attendance
    SmartRoomSystem *-- A3EquipmentControl
    SmartRoomSystem --> FipaBroker
    FipaBroker --> A1AccessControl
    FipaBroker --> A2Attendance
    FipaBroker --> A3EquipmentControl
```
