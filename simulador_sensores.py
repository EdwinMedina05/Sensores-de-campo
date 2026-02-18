#!/usr/bin/env python3
"""Simulador de recepción serial para sensores de campo en presas."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import random
import time

RHO_AGUA = 1000  # kg/m^3
GRAVEDAD = 9.80665  # m/s^2
NIVEL_MAXIMO_REFERENCIA = 40.0  # m (ejemplo de cota máxima de presa)


@dataclass(frozen=True)
class SensorInfo:
    nombre: str
    principio: str
    magnitudes: list[str]
    unidades: list[str]
    observaciones: str


SENSORES: dict[str, SensorInfo] = {
    "1": SensorInfo(
        nombre="Sensor hidrostático sumergible",
        principio=(
            "Mide presión hidrostática en el fondo y la convierte a altura de "
            "columna de agua."
        ),
        magnitudes=["Presión", "Nivel de agua calculado"],
        unidades=["kPa", "m"],
        observaciones=(
            "Relación aproximada: h = P/(ρ·g). Es robusto y muy usado para "
            "medición continua de nivel."
        ),
    ),
    "2": SensorInfo(
        nombre="Sensor de radar/ultrasónico",
        principio=(
            "Emite una onda desde la parte superior, mide el tiempo de retorno y "
            "estima la distancia a la superficie."
        ),
        magnitudes=["Distancia al espejo de agua", "Nivel de agua calculado"],
        unidades=["m", "m"],
        observaciones=(
            "No requiere contacto con el agua, reduce problemas de corrosión y "
            "suciedad en el transductor."
        ),
    ),
    "3": SensorInfo(
        nombre="Medidor de flotador y cinta",
        principio=(
            "Un flotador sigue la superficie y su movimiento se traduce en una "
            "lectura mecánica de nivel."
        ),
        magnitudes=["Nivel de agua"],
        unidades=["m"],
        observaciones=(
            "Sistema simple de inspección/lectura local; puede integrarse con "
            "encoders para telemetría."
        ),
    ),
}


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def serializar(sensor_id: str, valor: float, unidad: str, extra: str | None = None) -> str:
    payload = f"SENSOR={sensor_id};VALOR={valor:.3f};UNIDAD={unidad};TS={now_iso()}"
    if extra:
        payload += f";{extra}"
    return f"<STX>{payload}<ETX>"


def medir_hidrostatico() -> tuple[float, float]:
    nivel = random.uniform(4.0, 35.0)
    presion_pa = RHO_AGUA * GRAVEDAD * nivel
    presion_kpa = presion_pa / 1000
    return presion_kpa, nivel


def medir_radar_ultrasonico() -> tuple[float, float]:
    nivel = random.uniform(2.0, NIVEL_MAXIMO_REFERENCIA)
    distancia = NIVEL_MAXIMO_REFERENCIA - nivel
    return distancia, nivel


def medir_flotador() -> float:
    return random.uniform(1.5, 32.0)


def imprimir_ficha_sensores() -> None:
    print("\n=== Medidas típicas por tipo de sensor ===")
    for clave, info in SENSORES.items():
        print(f"\n[{clave}] {info.nombre}")
        print(f"  - Principio: {info.principio}")
        print(f"  - Magnitudes medidas: {', '.join(info.magnitudes)}")
        print(f"  - Unidades: {', '.join(info.unidades)}")
        print(f"  - Nota técnica: {info.observaciones}")


def simular_sensor_unico() -> None:
    print("\nSeleccione sensor para simular trama serial:")
    print("  1) Hidrostático")
    print("  2) Radar/Ultrasónico")
    print("  3) Flotador y cinta")
    opcion = input("Opción: ").strip()

    if opcion == "1":
        presion_kpa, nivel = medir_hidrostatico()
        print("\nTramas recibidas:")
        print(serializar("HIDRO_P", presion_kpa, "kPa"))
        print(serializar("HIDRO_H", nivel, "m", "ORIGEN=calc_hidrostatica"))
    elif opcion == "2":
        distancia, nivel = medir_radar_ultrasonico()
        print("\nTramas recibidas:")
        print(serializar("RADAR_D", distancia, "m"))
        print(serializar("RADAR_H", nivel, "m", "ORIGEN=eco_tiempo_vuelo"))
    elif opcion == "3":
        nivel = medir_flotador()
        print("\nTrama recibida:")
        print(serializar("FLOTADOR_H", nivel, "m", "ORIGEN=lectura_mecanica"))
    else:
        print("Opción no válida.")


def simular_monitoreo_remoto() -> None:
    print("\nMonitoreo remoto (datalogger):")
    print("Se enviarán 5 lotes con datos de múltiples sensores.\n")

    for lote in range(1, 6):
        presion_kpa, nivel_hidro = medir_hidrostatico()
        distancia, nivel_radar = medir_radar_ultrasonico()
        nivel_flotador = medir_flotador()

        print(f"--- Lote {lote} ---")
        print(serializar("HIDRO_P", presion_kpa, "kPa", "NODO=PRESA_A"))
        print(serializar("HIDRO_H", nivel_hidro, "m", "NODO=PRESA_A"))
        print(serializar("RADAR_D", distancia, "m", "NODO=PRESA_A"))
        print(serializar("RADAR_H", nivel_radar, "m", "NODO=PRESA_A"))
        print(serializar("FLOTADOR_H", nivel_flotador, "m", "NODO=PRESA_A"))
        print("ENVIO=OK;CANAL=4G/LORA\n")
        time.sleep(0.4)


def menu() -> None:
    while True:
        print("\n==============================")
        print(" Simulador serial de sensores ")
        print("==============================")
        print("1) Ver medidas de cada sensor")
        print("2) Simular recepción serial por sensor")
        print("3) Simular monitoreo remoto (datalogger)")
        print("4) Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            imprimir_ficha_sensores()
        elif opcion == "2":
            simular_sensor_unico()
        elif opcion == "3":
            simular_monitoreo_remoto()
        elif opcion == "4":
            print("Hasta luego.")
            break
        else:
            print("Opción inválida, intente nuevamente.")


if __name__ == "__main__":
    random.seed()
    menu()
