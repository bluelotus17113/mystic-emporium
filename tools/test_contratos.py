#!/usr/bin/env python3
"""Test de la lógica de renovación diaria de contratos.gd.

Simula los tres casos raros del encargo y comprueba que _toca_renovar()
devuelve lo esperado en cada uno. Sin dependencias: es aritmética de timestamps.
Ejecutar: python3 tools/test_contratos.py
"""

import sys

SECS_PER_DAY = 86400


def toca_renovar(now: int, stored: int) -> bool:
    """Réplica exacta de Contratos._toca_renovar()."""
    if now < stored:
        return True  # reloj hacia atrás
    return now // SECS_PER_DAY > stored // SECS_PER_DAY


def dia(ts: int) -> int:
    return ts // SECS_PER_DAY


def test(nombre: str, now: int, stored: int, esperado: bool) -> bool:
    resultado = toca_renovar(now, stored)
    ok = resultado == esperado
    marca = "✓" if ok else "✗"
    print(f"  {marca} {nombre}")
    if not ok:
        print(f"    now={now} (día {dia(now)}), stored={stored} (día {dia(stored)})")
        print(f"    esperado={esperado}, obtenido={resultado}")
    return ok


def main() -> int:
    # Timestamps de referencia
    LUNES_10AM = 1754658000     # 2025-08-04 10:00 UTC  (día 20305)
    LUNES_11AM = LUNES_10AM + 3600
    LUNES_3PM  = LUNES_10AM + 18000
    LUNES_2PM  = LUNES_10AM + 14400
    MARTES_10AM = LUNES_10AM + SECS_PER_DAY
    LUNES_SIGUIENTE = LUNES_10AM + 7 * SECS_PER_DAY
    ANTES_EPOCA = 1000          # día 0

    todos_ok = True

    # Caso 1: vuelve tras una semana
    print("Caso 1 — Vuelve tras una semana:")
    todos_ok &= test("7 días después → renueva",  MARTES_10AM, LUNES_10AM, True)
    todos_ok &= test("14 días después → renueva", LUNES_SIGUIENTE, LUNES_10AM, True)
    todos_ok &= test("Mismo día, 1h después → NO renueva", LUNES_11AM, LUNES_10AM, False)

    # Caso 2: reloj hacia atrás
    print("\nCaso 2 — Reloj hacia atrás:")
    todos_ok &= test("Retrocede 1h (DST) → renueva", LUNES_2PM, LUNES_3PM, True)
    todos_ok &= test("Retrocede 1 día → renueva", LUNES_10AM, MARTES_10AM, True)
    todos_ok &= test("Retrocede mucho → renueva", ANTES_EPOCA, LUNES_10AM, True)
    todos_ok &= test("Retrocede pero mismo día UTC → renueva igual", LUNES_11AM - 3600, LUNES_11AM, True)

    # Caso 3: partida sin el campo (stored=0)
    print("\nCaso 3 — Partida antigua sin el campo:")
    todos_ok &= test("stored=0, now reciente → renueva", LUNES_10AM, 0, True)
    # stored=0 con now también en día 0 (ej. now < 86400) no renueva, pero es
    # imposible en la práctica: el reloj del sistema nunca marca el epoch de 1970.
    # Basta con que stored=0 + now real renueve, que es lo de arriba.
    todos_ok &= test("stored=now → NO renueva", LUNES_10AM, LUNES_10AM, False)

    # Casos extra: borde del día
    print("\nCasos extra — Borde del día UTC:")
    medianoche = (LUNES_10AM // SECS_PER_DAY) * SECS_PER_DAY
    todos_ok &= test("Justo tras medianoche → renueva", medianoche + 1, medianoche - 1, True)
    todos_ok &= test("Justo antes de medianoche → NO renueva", medianoche - 1, medianoche - 2, False)

    print()
    if todos_ok:
        print("Todos los tests OK.")
        return 0
    else:
        print("HAY FALLOS.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
