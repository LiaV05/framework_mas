# Arquitectura FC-MAS aplicada

## Las cinco capas

1. **Red física:** cámara exterior, cerradura, puestos con cámaras/ocupación, luces, sonido y pantalla.
2. **Sincronización:** reloj común, horario académico, versión de ocupación y correlación FIPA-ACL.
3. **Controlador de red:** A1 controla entrada, A2 mantiene ocupación/asistencia y A3 aplica equipos.
4. **Evaluación:** autorización, matrícula, puestos disponibles, ocupación y respuesta de dispositivos.
5. **Tolerancia a fallos:** denegación segura ante pérdida de cámara, apagado seguro ante pérdida de coordinación y registro de fallos.

## Workflow distribuido

1. Inicialización: cargar curso, puestos y suscripciones.
2. Supervisión: A1 observa la puerta; A2 observa puestos; A3 observa dispositivos.
3. Control: A1 autoriza; A2 registra/asigna/publica; A3 enciende/apaga.
4. Recuperación: la ocupación se resincroniza mediante la cámara del aula; los estados pasan a error seguro.

## Autoridad de estado

A2 es la autoridad de la ocupación. A1 y A3 reciben eventos publicados por el broker y nunca deben calcular el número de personas de forma independiente.
