import sys
from pathlib import Path

import numpy as np


# ============================================================
# CONFIGURACIÓN DE RUTAS
# ============================================================

ROOT = Path(__file__).resolve().parent

sys.path.append(str(ROOT))

ARCHIVO_DISENO = (
    ROOT
    / "data"
    / "diseno"
    / "diseno.dxf"
)

ARCHIVO_GRADIENTE = (
    ROOT
    / "data"
    / "diseno"
    / "gradiente.dxf"
)

ARCHIVO_LEVANTAMIENTO = (
    ROOT
    / "data"
    / "levantamiento"
    / "levantamiento.dxf"
)


# ============================================================
# IMPORTAR MÓDULOS
# ============================================================

from modules._dxf_reader_secciones import (
    leer_secciones_dxf
)

from modules.dxf_reader_gradiente import (
    leer_gradiente_dxf
)

from modules.dxf_reader_contornos_por_seccion import (
    leer_contornos_por_seccion_dxf
)

from modules.comparador_secciones import (
    comparar_seccion
)

from modules.evaluador_desviaciones import (
    evaluar_desviacion,
    evaluar_desviaciones,
    generar_resumen_evaluaciones,
    evaluaciones_a_filas
)


# ============================================================
# CONFIGURACIÓN DEL ANÁLISIS
# ============================================================

SECCIONES_EXCLUIDAS = {
    1,
    2,
    3,
    4
}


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

        print(
            f"CONTORNO REAL "
            f"{contorno['id']}"
        )

        print(
            f"Vértices: "
            f"{len(vertices)}"
        )

        if len(vertices) > 0:

            print(
                f"X: "
                f"{vertices[:, 0].min():.3f} "
                f"→ "
                f"{vertices[:, 0].max():.3f}"
            )

            print(
                f"Y: "
                f"{vertices[:, 1].min():.3f} "
                f"→ "
                f"{vertices[:, 1].max():.3f}"
            )

            print(
                f"Z: "
                f"{vertices[:, 2].min():.3f} "
                f"→ "
                f"{vertices[:, 2].max():.3f}"
            )


# ============================================================
# IMPRIMIR RESULTADO DE COMPARACIÓN
# ============================================================

def imprimir_comparacion(resultado):
    """
    Imprime el resultado generado por
    comparador_secciones.py.
    """

    sec = resultado["seccion"]

    print()
    print("=" * 60)
    print(
        f"SECCIÓN {sec}"
    )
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
        f"Diferencia área   : "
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
# IMPRIMIR EVALUACIÓN
# ============================================================

def imprimir_evaluacion(evaluacion):
    """
    Imprime la evaluación de desviación de una sección.
    """

    print()
    print("=" * 60)
    print(
        f"EVALUACIÓN SECCIÓN "
        f"{evaluacion['seccion']}"
    )
    print("=" * 60)

    print()

    print(
        f"Clasificación     : "
        f"{evaluacion['clasificacion']}"
    )

    print(
        f"Nivel criticidad  : "
        f"{evaluacion['nivel_criticidad']}"
    )

    print()

    print("DESCRIPCIÓN")
    print("-" * 60)

    print(
        evaluacion["descripcion"]
    )

    print()

    print("INDICADORES")
    print("-" * 60)

    print(
        f"Diferencia área   : "
        f"{evaluacion['diferencia_area']:+.3f} m²"
    )

    print(
        f"Área real / diseño: "
        f"{evaluacion['porcentaje_area']:.2f} %"
    )

    print(
        f"Diferencia altura : "
        f"{evaluacion['diferencia_altura']:+.3f} m"
    )

    print(
        f"Diferencia ancho  : "
        f"{evaluacion['diferencia_ancho']:+.3f} m"
    )

    print(
        f"Diferencia perímetro: "
        f"{evaluacion['diferencia_perimetro']:+.3f} m"
    )

    print(
        f"Distancia promedio: "
        f"{evaluacion['distancia_promedio']:.3f} m"
    )

    print()

    print("OBSERVACIÓN")
    print("-" * 60)

    print(
        evaluacion["observacion"]
    )


# ============================================================
# IMPRIMIR RESUMEN DE EVALUACIONES
# ============================================================

def imprimir_resumen(resumen):

    print()
    print("=" * 60)
    print("RESUMEN DE EVALUACIÓN")
    print("=" * 60)

    print()

    print(
        f"Secciones evaluadas : "
        f"{resumen['secciones_evaluadas']}"
    )

    print()

    print(
        f"Normales            : "
        f"{resumen['normales']}"
    )

    print(
        f"Subexcavaciones     : "
        f"{resumen['subexcavaciones']}"
    )

    print(
        f"Sobreexcavaciones   : "
        f"{resumen['sobreexcavaciones']}"
    )

    print()

    print("CRITICIDAD")
    print("-" * 60)

    print(
        f"Criticidad baja     : "
        f"{resumen['criticidad_baja']}"
    )

    print(
        f"Criticidad media    : "
        f"{resumen['criticidad_media']}"
    )

    print(
        f"Criticidad alta     : "
        f"{resumen['criticidad_alta']}"
    )


# ============================================================
# IMPRIMIR TABLA RESUMEN
# ============================================================

def imprimir_tabla(evaluaciones):

    print()
    print("=" * 60)
    print("TABLA RESUMEN DE DESVIACIONES")
    print("=" * 60)

    print()

    print(
        "SEC | CLASIFICACIÓN    | "
        "CRITICIDAD | DIF ÁREA | "
        "% ÁREA | DIST PROM"
    )

    print("-" * 85)

    for evaluacion in evaluaciones:

        sec = evaluacion["seccion"]

        clasificacion = (
            evaluacion["clasificacion"]
        )

        criticidad = (
            evaluacion["nivel_criticidad"]
        )

        diferencia_area = (
            evaluacion["diferencia_area"]
        )

        porcentaje_area = (
            evaluacion["porcentaje_area"]
        )

        distancia_promedio = (
            evaluacion["distancia_promedio"]
        )

        print(
            f"{sec:3d} | "
            f"{clasificacion:<17} | "
            f"{criticidad:<10} | "
            f"{diferencia_area:+8.3f} | "
            f"{porcentaje_area:7.2f} | "
            f"{distancia_promedio:9.3f}"
        )


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():

    print("=" * 60)
    print(
        "PRUEBA DE EVALUACIÓN "
        "DE DESVIACIONES"
    )
    print("=" * 60)

    # ========================================================
    # VALIDACIÓN DE ARCHIVOS
    # ========================================================

    archivos = {

        "Diseño":
            ARCHIVO_DISENO,

        "Gradiente":
            ARCHIVO_GRADIENTE,

        "Levantamiento":
            ARCHIVO_LEVANTAMIENTO
    }

    for nombre, archivo in archivos.items():

        if not archivo.exists():

            raise FileNotFoundError(
                f"No se encontró el archivo "
                f"de {nombre}: {archivo}"
            )

    # ========================================================
    # CARGAR DISEÑO
    # ========================================================

    print()
    print(
        "Cargando secciones de diseño..."
    )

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
    print(
        "Cargando gradiente..."
    )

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
    print(
        "Cargando levantamiento real..."
    )

    contornos = (
        leer_contornos_por_seccion_dxf(
            str(ARCHIVO_LEVANTAMIENTO)
        )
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
    # COMPARACIÓN
    # ========================================================

    print()
    print("=" * 60)
    print(
        "COMPARACIÓN DE SECCIONES"
    )
    print("=" * 60)

    print()
    print(
        "Se excluyen preliminarmente "
        "las secciones 1–4."
    )

    resultados_comparacion = []

    # --------------------------------------------------------
    # NORMAL POR DEFECTO
    # --------------------------------------------------------

    normal_default = np.array([
        -0.5,
        -0.866025403784,
        0.0
    ])

    normales = [
        normal_default
        for _ in secciones
    ]

    # --------------------------------------------------------
    # COMPARAR
    # --------------------------------------------------------

    for i, seccion in enumerate(
        secciones,
        start=1
    ):

        if i in SECCIONES_EXCLUIDAS:
            continue

        if i > len(contornos):

            print()

            print(
                f"ADVERTENCIA: "
                f"no existe contorno real "
                f"para la sección {i}."
            )

            continue

        resultado = comparar_seccion(

            seccion_diseno=seccion,

            contorno_real=contornos[i - 1],

            normal=normales[i - 1]
        )

        resultados_comparacion.append(
            resultado
        )

        imprimir_comparacion(
            resultado
        )

    # ========================================================
    # EVALUACIÓN DE DESVIACIONES
    # ========================================================

    print()
    print("=" * 60)
    print(
        "EVALUACIÓN DE DESVIACIONES"
    )
    print("=" * 60)

    # --------------------------------------------------------
    # IMPORTANTE:
    #
    # evaluar_desviaciones() devuelve:
    #
    # {
    #     "evaluaciones": [...],
    #     "resumen": {...}
    # }
    #
    # Por eso primero se guarda el resultado completo
    # y luego se extraen ambas partes.
    # --------------------------------------------------------

    resultado_evaluacion = (
        evaluar_desviaciones(
            resultados_comparacion
        )
    )

    evaluaciones = (
        resultado_evaluacion[
            "evaluaciones"
        ]
    )

    resumen = (
        resultado_evaluacion[
            "resumen"
        ]
    )

    # ========================================================
    # MOSTRAR EVALUACIONES
    # ========================================================

    for evaluacion in evaluaciones:

        imprimir_evaluacion(
            evaluacion
        )

    # ========================================================
    # RESUMEN
    # ========================================================

    imprimir_resumen(
        resumen
    )

    # ========================================================
    # TABLA
    # ========================================================

    imprimir_tabla(
        evaluaciones
    )

    # ========================================================
    # PRUEBA DE CONVERSIÓN A FILAS
    # ========================================================

    filas = evaluaciones_a_filas(
        evaluaciones
    )

    print()
    print("=" * 60)
    print(
        "PRUEBA DE CONVERSIÓN A FILAS"
    )
    print("=" * 60)

    print()

    print(
        f"Filas generadas: "
        f"{len(filas)}"
    )

    if filas:

        print()

        print(
            "Columnas generadas:"
        )

        for columna in filas[0].keys():

            print(
                f" - {columna}"
            )

    # ========================================================
    # PRUEBA FINALIZADA
    # ========================================================

    print()
    print("=" * 60)
    print(
        "PRUEBA FINALIZADA"
    )
    print("=" * 60)


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":

    main()