from modules._dxf_reader_secciones import leer_secciones_dxf
from modules.dxf_reader_contornos_por_seccion import (
    leer_contornos_por_seccion_dxf
)

from modules.comparador_secciones import (
    comparar_secciones
)

from modules.evaluador_operacional import evaluar_seccion_operacional, evaluaciones_operacionales_a_filas, evaluar_operacion



ARCHIVO_DISENO = "data/diseno/diseno.dxf"

ARCHIVO_LEVANTAMIENTO = (
    "data/levantamiento/levantamiento.dxf"
)


# ============================================================
# CARGAR INFORMACIÓN
# ============================================================

secciones = leer_secciones_dxf(
    ARCHIVO_DISENO
)

contornos = leer_contornos_por_seccion_dxf(
    ARCHIVO_LEVANTAMIENTO
)


# ============================================================
# COMPARACIÓN GEOMÉTRICA
# ============================================================

comparacion = comparar_secciones(
    secciones,
    contornos
)

resultados = comparacion["resultados"]


# ============================================================
# EQUIPO
# ============================================================

ancho_equipo = 3.0
alto_equipo = 3.0
holgura = 0.50


# ============================================================
# EVALUACIÓN OPERACIONAL
# ============================================================

resultado_operacional = evaluar_operacion(
    resultados,
    ancho_equipo,
    alto_equipo,
    holgura
)


# ============================================================
# RESULTADOS
# ============================================================

print("\nRESUMEN OPERACIONAL")
print("-------------------")

print(
    resultado_operacional["resumen"]
)


print("\nDETALLE")
print("-------")

filas = evaluaciones_operacionales_a_filas(
    resultado_operacional["evaluaciones"]
)

for fila in filas:
    print(fila)