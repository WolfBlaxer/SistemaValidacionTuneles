import sys
from pathlib import Path

import numpy as np


# ============================================================
# CONFIGURACIÓN DE RUTAS
# ============================================================

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT))

ARCHIVO_DISENO = ROOT / "data" / "diseno" / "diseno.dxf"
ARCHIVO_GRADIENTE = ROOT / "data" / "diseno" / "gradiente.dxf"
ARCHIVO_LEVANTAMIENTO = ROOT / "data" / "levantamiento" / "levantamiento.dxf"


# ============================================================
# IMPORTAR MÓDULOS
# ============================================================

from modules._dxf_reader_secciones import leer_secciones_dxf
from modules.dxf_reader_gradiente import leer_gradiente_dxf
from modules.dxf_reader_contornos_por_seccion import (
    leer_contornos_por_seccion_dxf
)

from modules.comparador_secciones import (
    comparar_secciones
)


# ============================================================
# CONFIGURACIÓN DEL ANÁLISIS
# ============================================================

# Secciones preliminarmente excluidas porque corresponden
# a sectores donde existe intersección de calle / zanja.
#
# Posteriormente, cuando se corrija el archivo de diseño.dxf,
# estas secciones podrán volver a incluirse.

SECCIONES_EXCLUIDAS = {1, 2, 3, 4}


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def imprimir_contornos_reales(contornos):
    """
    Muestra información básica de los contornos obtenidos
    desde el levantamiento.
    """

    print("=" * 60)
    print("INFORMACIÓN DEL LEVANTAMIENTO")
    print("=" * 60)

    for contorno in contornos:

        vertices = np.asarray(
            contorno["vertices"],
            dtype=float
        )

        print()
        print(f"CONTORNO REAL {contorno['id']}")
        print(f"Vértices: {len(vertices)}")

        if len(vertices) > 0:

            print(
                f"X: {vertices[:, 0].min():.3f} "
                f"→ {vertices[:, 0].max():.3f}"
            )

            print(
                f"Y: {vertices[:, 1].min():.3f} "
                f"→ {vertices[:, 1].max():.3f}"
            )

            print(
                f"Z: {vertices[:, 2].min():.3f} "
                f"→ {vertices[:, 2].max():.3f}"
            )


def imprimir_resultado(resultado):
    """
    Imprime el resultado generado por comparador_secciones.py.
    """

    sec = resultado["seccion"]

    print()
    print("=" * 60)
    print(f"SECCIÓN {sec}")
    print("=" * 60)

    # --------------------------------------------------------
    # DISEÑO
    # --------------------------------------------------------

    diseno = resultado["diseno"]

    print()
    print("MÉTRICAS DE DISEÑO")
    print("-" * 60)

    print(
        f"Área             : "
        f"{diseno['area']:.3f} m²"
    )

    print(
        f"Perímetro        : "
        f"{diseno['perimetro']:.3f} m"
    )

    print(
        f"Altura           : "
        f"{diseno['altura']:.3f} m"
    )

    print(
        f"Ancho            : "
        f"{diseno['ancho']:.3f} m"
    )

    print(
        f"Vértices         : "
        f"{diseno['vertices']}"
    )

    # --------------------------------------------------------
    # LEVANTAMIENTO
    # --------------------------------------------------------

    real = resultado["levantamiento"]

    print()
    print("MÉTRICAS DE LEVANTAMIENTO")
    print("-" * 60)

    print(
        f"Área             : "
        f"{real['area']:.3f} m²"
    )

    print(
        f"Perímetro        : "
        f"{real['perimetro']:.3f} m"
    )

    print(
        f"Altura           : "
        f"{real['altura']:.3f} m"
    )

    print(
        f"Ancho            : "
        f"{real['ancho']:.3f} m"
    )

    print(
        f"Vértices         : "
        f"{real['vertices']}"
    )

    # --------------------------------------------------------
    # COMPARACIÓN
    # --------------------------------------------------------

    comparacion = resultado["diferencias"]

    print()
    print("COMPARACIÓN")
    print("-" * 60)

    print(
        f"Diferencia área  : "
        f"{comparacion['area']:+.3f} m²"
    )

    print(
        f"Área real / diseño: "
        f"{comparacion['porcentaje_area']:.2f} %"
    )

    print(
        f"Diferencia altura : "
        f"{comparacion['altura']:+.3f} m"
    )

    print(
        f"Diferencia ancho  : "
        f"{comparacion['ancho']:+.3f} m"
    )

    print(
        f"Diferencia perímetro: "
        f"{comparacion['perimetro']:+.3f} m"
    )

    print(
        f"Distancia centroides: "
        f"{comparacion['distancia_centroides']:.3f} m"
    )

    # --------------------------------------------------------
    # DISTANCIAS
    # --------------------------------------------------------

    distancia = resultado["distancias"]

    print()
    print("DISTANCIA ENTRE CONTORNOS")
    print("-" * 60)

    print(
        f"Mínima           : "
        f"{distancia['minima']:.3f} m"
    )

    print(
        f"Máxima           : "
        f"{distancia['maxima']:.3f} m"
    )

    print(
        f"Promedio         : "
        f"{distancia['promedio']:.3f} m"
    )

    print(
        f"Mediana          : "
        f"{distancia['mediana']:.3f} m"
    )


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():

    print("=" * 60)
    print("PRUEBA DE COMPARACIÓN DE SECCIONES 3D")
    print("=" * 60)

    # ========================================================
    # VALIDACIÓN DE ARCHIVOS
    # ========================================================

    archivos = {
        "Diseño": ARCHIVO_DISENO,
        "Gradiente": ARCHIVO_GRADIENTE,
        "Levantamiento": ARCHIVO_LEVANTAMIENTO,
    }

    for nombre, archivo in archivos.items():

        if not archivo.exists():

            raise FileNotFoundError(
                f"No se encontró el archivo de "
                f"{nombre}: {archivo}"
            )

    # ========================================================
    # CARGAR DISEÑO
    # ========================================================

    print()
    print("Cargando secciones de diseño...")

    secciones = leer_secciones_dxf(
        str(ARCHIVO_DISENO)
    )

    print(
        f"Secciones cargadas: "
        f"{len(secciones)}"
    )

    # ========================================================
    # CARGAR GRADIENTE
    # ========================================================

    print()
    print("Cargando gradiente...")

    gradiente = leer_gradiente_dxf(
        str(ARCHIVO_GRADIENTE)
    )

    print(
        f"Puntos de gradiente: "
        f"{len(gradiente)}"
    )

    # ========================================================
    # CARGAR LEVANTAMIENTO
    # ========================================================

    print()
    print("Cargando levantamiento real...")

    contornos = leer_contornos_por_seccion_dxf(
        str(ARCHIVO_LEVANTAMIENTO)
    )

    print(
        f"Contornos reales cargados: "
        f"{len(contornos)}"
    )

    # ========================================================
    # INFORMACIÓN DEL LEVANTAMIENTO
    # ========================================================

    imprimir_contornos_reales(
        contornos
    )

    # ========================================================
    # ANÁLISIS
    # ========================================================

    print()
    print("=" * 60)
    print("ANÁLISIS DE SECCIONES")
    print("=" * 60)

    print()
    print(
        "Se excluyen preliminarmente "
        "las secciones 1–4."
    )

    # ========================================================
    # VALIDACIÓN DE CANTIDADES
    # ========================================================

    if len(secciones) != len(contornos):

        raise ValueError(
            "La cantidad de secciones de diseño "
            "no coincide con la cantidad de "
            "contornos reales."
        )

    # ========================================================
    # NORMALES
    # ========================================================

    normal_default = np.array([
        -0.5,
        -0.866025403784,
        0.0
    ])

    normales = [
        normal_default
        for _ in secciones
    ]

    # ========================================================
    # COMPARACIÓN COMPLETA
    # ========================================================

    resultado_completo = comparar_secciones(

        secciones_diseno=secciones,

        contornos_reales=contornos,

        normales=normales,

        excluir=SECCIONES_EXCLUIDAS
    )

    # ========================================================
    # RESULTADOS
    # ========================================================

    resultados = resultado_completo["resultados"]

    for resultado in resultados:

        imprimir_resultado(
            resultado
        )

    # ========================================================
    # RESUMEN GENERAL
    # ========================================================

    resumen = resultado_completo["resumen"]

    print()
    print("=" * 60)
    print("RESUMEN GENERAL")
    print("=" * 60)

    print()

    print(
        f"Secciones analizadas : "
        f"{resumen['secciones_analizadas']}"
    )

    print(
        f"Área diseño promedio : "
        f"{resumen['area_diseno_promedio']:.3f} m²"
    )

    print(
        f"Área real promedio   : "
        f"{resumen['area_real_promedio']:.3f} m²"
    )

    print(
        f"Diferencia área prom.: "
        f"{resumen['diferencia_area_promedio']:+.3f} m²"
    )

    print(
        f"Distancia promedio   : "
        f"{resumen['distancia_promedio']:.3f} m"
    )

    # ========================================================
    # TABLA RESUMEN
    # ========================================================

    print()
    print("RESUMEN POR SECCIÓN")
    print()

    print(
        "SEC | AREA DIS | AREA REAL | "
        "DIF AREA | % AREA | DIST PROM"
    )

    print("-" * 75)

    for r in resultados:

        sec = r["seccion"]

        area_dis = r["diseno"]["area"]

        area_real = r["levantamiento"]["area"]

        dif_area = r["diferencias"]["area"]

        porcentaje = r["diferencias"]["porcentaje_area"]

        distancia = r["distancias"]["promedio"]

        print(
            f"{sec:3d} | "
            f"{area_dis:9.3f} | "
            f"{area_real:9.3f} | "
            f"{dif_area:+8.3f} | "
            f"{porcentaje:7.2f} | "
            f"{distancia:9.3f}"
        )

    # ========================================================
    # FINAL
    # ========================================================

    print()
    print("=" * 60)
    print("PRUEBA FINALIZADA")
    print("=" * 60)


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":
    main()