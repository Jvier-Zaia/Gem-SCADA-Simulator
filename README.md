# 🏭 Gem SCADA Simulator

**Gem SCADA Simulator** es un "Gemelo Digital" (Digital Twin) de procesos de cristalización industrial, diseñado para demostrar conceptos aplicables a la automatización de la Industria 4.0. El proyecto simula el crecimiento de gemas sintéticas (Zafiro, Rubí, Diamante, etc.) controlando las condiciones termodinámicas mediante algoritmos estándar de la industria.

## 🌟 Características Principales

- **Controlador PID Integrado:** Utiliza un algoritmo Proporcional-Integral-Derivativo realista para estabilizar la temperatura y presión del horno frente a perturbaciones estocásticas simuladas.
- **Simulación Física de Materiales:** Modelos orientados a objetos (`gems.py`) con requerimientos de temperatura, presión y tolerancias científicas reales (e.g. proceso Verneuil para Zafiro vs HPHT para Diamantes).
- **HMI (Human-Machine Interface) en Terminal:** Interfaz SCADA interactiva construida con `curses`, con visualización de estado de sensores, alarmas y dibujo abstracto del cristal en tiempo real.
- **Data Logging:** Sistema automático que registra cada "run" del proceso industrial en una base de datos `SQLite` con métricas de calidad y permite la exportación a `CSV` para análisis de datos posterior.

## 🛠️ Stack Tecnológico

- **Python 3.x**
- **Librería Standard:** `curses` (UI), `sqlite3` (DB), `csv`, `time`, `random`.
- **Paradigma:** Programación Orientada a Objetos (OOP).

## 🚀 Cómo ejecutarlo

Abre tu terminal (PowerShell, CMD, Bash) y ejecuta:
```bash
python main.py
```
> Nota: El menú principal contiene descripciones "dummy-proof" e interactivas de cada gema.

## 🔧 Controles del SCADA (Operador)

Durante una simulación activa:
- `+` / `-` : Intervención manual del operador. Inyecta calor (+50°C) o refrigerante (-50°C) para perturbar el sistema y observar cómo el **PID** trabaja para estabilizar la variable de nuevo al setpoint ideal.
- `Q` : Abortar proceso (Emergency Stop).

## 💡 Conceptos Industriales Demostrados

1. **Digital Twins:** Creación de un modelo de software de un proceso físico real.
2. **Lazos de Control Cerrado:** Implementación matemática del controlador PID y gestión de anti-windup.
3. **Manejo de Tolerancias:** Las gemas difíciles (Diamante) requieren márgenes de error mínimos (< 0.5%), simulando la precisión de equipos industriales high-end.
4. **Data Logging y Trazabilidad:** Crucial para normas de calidad y SCADA real en plantas.
