import numpy as np


# ============================================================
# CONFIGURACIÓN
# ============================================================

# Umbral de subexcavación que puede generar problemas
# para instalaciones posteriores o tránsito operacional.
UMBRAL_SUBEXCAVACION = 0.20  # metros

# Umbral de sobreexcavación que puede ser relevante
# desde el punto de vista de estabilidad / fortificación.
UMBRAL_SOBREEXCAVACION = 0.50  # metros


# ============================================================
# EVALUACIÓN DE UNA SECCIÓN
# ============================================================

def evaluar_desviacion(resultado):
    """
    Evalúa las desviaciones geométricas de una sección.

    La evaluación distingue entre:

        - NORMAL
        - SUBEXCAVACIÓN
        - SOBREEXCAVACIÓN

    Además, asigna un nivel de criticidad de acuerdo
    con los umbrales definidos.

    Parámetros
    ----------
    resultado : dict
        Resultado generado por comparador_secciones.py.

    Retorna
    -------
    dict
        Evaluación de la sección.
    """

    seccion = resultado["seccion"]

    diferencias = resultado["diferencias"]
    distancias = resultado["distancias"]

    diferencia_area = diferencias["area"]
    porcentaje_area = diferencias["porcentaje_area"]

    diferencia_altura = diferencias["altura"]
    diferencia_ancho = diferencias["ancho"]
    diferencia_perimetro = diferencias["perimetro"]

    distancia_promedio = distancias["promedio"]

    # ========================================================
    # DETERMINAR TIPO DE DESVIACIÓN
    # ========================================================

    # Se utiliza principalmente la diferencia de área
    # para determinar si existe sobre o subexcavación.

    if diferencia_area > 0:

        clasificacion = "SOBREEXCAVACIÓN"

        descripcion = (
            "El área real de la excavación es mayor que "
            "el área definida en el diseño."
        )

    elif diferencia_area < 0:

        clasificacion = "SUBEXCAVACIÓN"

        descripcion = (
            "El área real de la excavación es menor que "
            "el área definida en el diseño."
        )

    else:

        clasificacion = "NORMAL"

        descripcion = (
            "El área real coincide con el área de diseño."
        )

    # ========================================================
    # NIVEL DE CRITICIDAD
    # ========================================================

    nivel_criticidad = "BAJA"

    observacion = (
        "La desviación observada no supera los umbrales "
        "definidos para generar una alerta específica."
    )

    # --------------------------------------------------------
    # SUBEXCAVACIÓN
    # --------------------------------------------------------

    if clasificacion == "SUBEXCAVACIÓN":

        # Se consideran altura y ancho porque una reducción
        # importante de la sección puede afectar posteriormente
        # la instalación de infraestructura o el tránsito.

        subexcavacion_altura = abs(diferencia_altura)
        subexcavacion_ancho = abs(diferencia_ancho)

        mayor_subexcavacion = max(
            subexcavacion_altura,
            subexcavacion_ancho
        )

        if mayor_subexcavacion >= UMBRAL_SUBEXCAVACION:

            nivel_criticidad = "MEDIA"

            observacion = (
                "La subexcavación supera los 20 cm en altura "
                "o ancho. Esta condición podría generar "
                "restricciones para la instalación posterior "
                "de muros, tuberías, servicios u otra "
                "infraestructura, además de reducir el espacio "
                "disponible para la operación de equipos."
            )

        else:

            nivel_criticidad = "BAJA"

            observacion = (
                "Existe subexcavación, pero la reducción "
                "geométrica se mantiene por debajo del "
                "umbral de 20 cm considerado para alerta "
                "operacional."
            )

    # --------------------------------------------------------
    # SOBREEXCAVACIÓN
    # --------------------------------------------------------

    elif clasificacion == "SOBREEXCAVACIÓN":

        sobreexcavacion_altura = abs(diferencia_altura)
        sobreexcavacion_ancho = abs(diferencia_ancho)

        mayor_sobreexcavacion = max(
            sobreexcavacion_altura,
            sobreexcavacion_ancho
        )

        if mayor_sobreexcavacion >= UMBRAL_SOBREEXCAVACION:

            nivel_criticidad = "ALTA"

            observacion = (
                "La sobreexcavación supera los 50 cm en altura "
                "o ancho. Esta condición debe ser revisada "
                "desde el punto de vista geomecánico y de "
                "fortificación, ya que puede modificar la "
                "geometría prevista y las condiciones de "
                "estabilidad de la excavación."
            )

        else:

            nivel_criticidad = "MEDIA"

            observacion = (
                "Existe sobreexcavación, pero la desviación "
                "se mantiene por debajo de 50 cm. Se recomienda "
                "realizar seguimiento para determinar si la "
                "condición afecta el diseño o la fortificación."
            )

    # ========================================================
    # RESULTADO
    # ========================================================

    return {

        "seccion": seccion,

        "clasificacion": clasificacion,

        "descripcion": descripcion,

        "diferencia_area": float(
            diferencia_area
        ),

        "porcentaje_area": float(
            porcentaje_area
        ),

        "diferencia_altura": float(
            diferencia_altura
        ),

        "diferencia_ancho": float(
            diferencia_ancho
        ),

        "diferencia_perimetro": float(
            diferencia_perimetro
        ),

        "distancia_promedio": float(
            distancia_promedio
        ),

        "nivel_criticidad": nivel_criticidad,

        "observacion": observacion
    }


# ============================================================
# EVALUACIÓN COMPLETA
# ============================================================

def evaluar_desviaciones(resultados_comparacion):
    """
    Evalúa todas las secciones obtenidas desde
    comparador_secciones.py.

    Parámetros
    ----------
    resultados_comparacion : list
        Lista de resultados generados por comparar_seccion()
        o extraídos desde comparar_secciones()["resultados"].

    Retorna
    -------
    dict
        {
            "evaluaciones": [...],
            "resumen": {...}
        }
    """

    evaluaciones = []

    for resultado in resultados_comparacion:

        evaluacion = evaluar_desviacion(
            resultado
        )

        evaluaciones.append(
            evaluacion
        )

    resumen = generar_resumen_evaluaciones(
        evaluaciones
    )

    return {
        "evaluaciones": evaluaciones,
        "resumen": resumen
    }


# ============================================================
# RESUMEN DE EVALUACIONES
# ============================================================

def generar_resumen_evaluaciones(evaluaciones):
    """
    Genera un resumen general de las desviaciones.

    Permite conocer cuántas secciones presentan:

        - condición normal
        - subexcavación
        - sobreexcavación
        - criticidad baja
        - criticidad media
        - criticidad alta
    """

    if not evaluaciones:

        return {
            "secciones_evaluadas": 0,
            "normales": 0,
            "subexcavaciones": 0,
            "sobreexcavaciones": 0,
            "criticidad_baja": 0,
            "criticidad_media": 0,
            "criticidad_alta": 0
        }

    normales = 0
    subexcavaciones = 0
    sobreexcavaciones = 0

    criticidad_baja = 0
    criticidad_media = 0
    criticidad_alta = 0

    for evaluacion in evaluaciones:

        clasificacion = evaluacion[
            "clasificacion"
        ]

        criticidad = evaluacion[
            "nivel_criticidad"
        ]

        # ----------------------------------------------------
        # CLASIFICACIÓN
        # ----------------------------------------------------

        if clasificacion == "NORMAL":

            normales += 1

        elif clasificacion == "SUBEXCAVACIÓN":

            subexcavaciones += 1

        elif clasificacion == "SOBREEXCAVACIÓN":

            sobreexcavaciones += 1

        # ----------------------------------------------------
        # CRITICIDAD
        # ----------------------------------------------------

        if criticidad == "BAJA":

            criticidad_baja += 1

        elif criticidad == "MEDIA":

            criticidad_media += 1

        elif criticidad == "ALTA":

            criticidad_alta += 1

    return {

        "secciones_evaluadas": len(
            evaluaciones
        ),

        "normales": normales,

        "subexcavaciones": subexcavaciones,

        "sobreexcavaciones": sobreexcavaciones,

        "criticidad_baja": criticidad_baja,

        "criticidad_media": criticidad_media,

        "criticidad_alta": criticidad_alta
    }


# ============================================================
# CONVERSIÓN A TABLA
# ============================================================

def evaluaciones_a_filas(evaluaciones):
    """
    Convierte las evaluaciones a una lista de diccionarios.

    Esta estructura será útil posteriormente para:

        pandas.DataFrame()
        Streamlit
        exportación a Excel / CSV
    """

    filas = []

    for e in evaluaciones:

        filas.append({

            "Sección":
                e["seccion"],

            "Clasificación":
                e["clasificacion"],

            "Descripción":
                e["descripcion"],

            "Diferencia área (m²)":
                e["diferencia_area"],

            "Área real / diseño (%)":
                e["porcentaje_area"],

            "Diferencia altura (m)":
                e["diferencia_altura"],

            "Diferencia ancho (m)":
                e["diferencia_ancho"],

            "Diferencia perímetro (m)":
                e["diferencia_perimetro"],

            "Distancia promedio (m)":
                e["distancia_promedio"],

            "Nivel de criticidad":
                e["nivel_criticidad"],

            "Observación":
                e["observacion"]
        })

    return filas