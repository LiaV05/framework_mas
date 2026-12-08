# framework_mas

Implementación ejecutable del framework **FC-MAS** para el caso de una **Sala Inteligente**.

## Contenido

- Sistema distribuido en tres agentes: A1 acceso, A2 asistencia y puestos, A3 equipos.
- Broker ligero compatible con el flujo de mensajes **FIPA-ACL** y ontología `sala_inteligente_v1`.
- Estado de ocupación con versión y timestamp para evitar lecturas inconsistentes.
- Manejo de entradas autorizadas, denegaciones, asignación/liberación de puestos y fallos de equipos.
- Pruebas unitarias, demo por consola y CI con GitHub Actions.

## Instalar y ejecutar

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
sala-inteligente
```

También puede ejecutarse la demo completa:

```bash
PYTHONPATH=src python examples/demo.py
```

## Pruebas

```bash
python -m pip install pytest
pytest
```

## Arquitectura

- [Diseño FC-MAS](docs/architecture.md)
- [Diagramas UML en Mermaid](docs/uml.md)

## Agentes

| Agente | Responsabilidad | Performa principales |
|---|---|---|
| A1 | Identifica al estudiante, verifica matrícula y controla la puerta | `inform`, `failure` |
| A2 | Registra asistencia, asigna puestos y publica ocupación | `inform`, `agree`, `refuse` |
| A3 | Decide luces, sonido y pantalla según clase y ocupación | `inform`, `failure` |

## Flujo

```text
Estudiante -> A1: cámara/identificador
A1 -> SGDB: curso activo y matrícula
A1 -> A2: inform(acceso_autorizado)
A2 -> Estado: registrar asistencia y puesto
A2 -> Broker: inform(room_occupancy_changed)
Broker -> A1/A3: publicar ocupación
A3 -> Dispositivos: encender/apagar
```

## Requisitos cubiertos

- RF-A1.1–RF-A1.6
- RF-A2.1–RF-A2.4
- RF-A3.1–RF-A3.3

## Referencias proporcionadas

- `Tarea_Sala_Inteligente.pdf`
- `Multi-Agent_Systems_A_Survey_About_Its_Components_Framework_and_Workflow.pdf`
