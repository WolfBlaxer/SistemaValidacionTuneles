# ============================================================
# EVALUADOR OPERACIONAL
# ============================================================

def evaluar_seccion_operacional(
    resultado_comparacion,
    ancho_equipo,
    alto_equipo,
    holgura=0.50
):
    """
    Evalúa la factibilidad geométrica de tránsito de un equipo
    en una sección del levantamiento.

    Parámetros
    ----------
    resultado_comparacion : dict
        Resultado generado por comparar_seccion().

    ancho_equipo : float
        Ancho del equipo en metros.

    alto_equipo : float
        Altura del equipo en metros.

    holgura : float
        Holgura mínima de seguridad en metros.

        Se considera:
        - holgura lateral a ambos lados del equipo;
        - holgura vertical sobre el equipo.

    Retorna
    -------
    dict
        Resultado de evaluación operacional de la sección.
    """

    # --------------------------------------------------------
    # VALIDACIÓN
    # --------------------------------------------------------

    ancho_equipo = float(ancho_equipo)
    alto_equipo = float(alto_equipo)
    holgura = float(holgura)

    if ancho_equipo <= 0:
        raise ValueError(
            "El ancho del equipo debe ser mayor que cero."
        )

    if alto_equipo <= 0:
        raise ValueError(
            "La altura del equipo debe ser mayor que cero."
        )

    if holgura < 0:
        raise ValueError(
            "La holgura no puede ser negativa."
        )

    # --------------------------------------------------------
    # IDENTIFICACIÓN DE SECCIÓN
    # --------------------------------------------------------

    numero_seccion = resultado_comparacion.get(
        "seccion",
        None
    )

    # --------------------------------------------------------
    # DIMENSIONES REALES DEL LEVANTAMIENTO
    # --------------------------------------------------------

    levantamiento = resultado_comparacion.get(
        "levantamiento",
        {}
    )

    ancho_disponible = float(
        levantamiento.get("ancho", 0.0)
    )

    altura_disponible = float(
        levantamiento.get("altura", 0.0)
    )

    # --------------------------------------------------------
    # DIMENSIONES MÍNIMAS REQUERIDAS
    # --------------------------------------------------------

    ancho_requerido = (
        ancho_equipo
        + 2.0 * holgura
    )

    altura_requerida = (
        alto_equipo
        + holgura
    )

    # --------------------------------------------------------
    # MÁRGENES DISPONIBLES
    # --------------------------------------------------------

    margen_ancho = (
        ancho_disponible
        - ancho_requerido
    )

    margen_altura = (
        altura_disponible
        - altura_requerida
    )

    # --------------------------------------------------------
    # EVALUACIÓN INDIVIDUAL
    # --------------------------------------------------------

    cumple_ancho = (
        ancho_disponible >= ancho_requerido
    )

    cumple_altura = (
        altura_disponible >= altura_requerida
    )

    # --------------------------------------------------------
    # CLASIFICACIÓN
    # --------------------------------------------------------

    if cumple_ancho and cumple_altura:

        estado = "Tránsito factible"
        restriccion = "Sin restricción geométrica"

    elif not cumple_ancho and not cumple_altura:

        estado = "Restricción potencial"
        restriccion = "Ancho y altura insuficientes"

    elif not cumple_ancho:

        estado = "Restricción potencial"
        restriccion = "Ancho insuficiente"

    else:

        estado = "Restricción potencial"
        restriccion = "Altura insuficiente"

    # --------------------------------------------------------
    # RESULTADO
    # --------------------------------------------------------

    return {

        "seccion": numero_seccion,

        "equipo": {
            "ancho": ancho_equipo,
            "alto": alto_equipo,
            "holgura": holgura
        },

        "disponible": {
            "ancho": ancho_disponible,
            "altura": altura_disponible
        },

        "requerido": {
            "ancho": ancho_requerido,
            "altura": altura_requerida
        },

        "margenes": {
            "ancho": margen_ancho,
            "altura": margen_altura
        },

        "cumplimiento": {
            "ancho": cumple_ancho,
            "altura": cumple_altura
        },

        "estado": estado,

        "restriccion": restriccion
    }


# ============================================================
# EVALUAR TODAS LAS SECCIONES
# ============================================================

def evaluar_operacion(
    resultados_comparacion,
    ancho_equipo,
    alto_equipo,
    holgura=0.50
):
    """
    Evalúa operacionalmente todas las secciones previamente
    procesadas por el módulo comparador.
    """

    evaluaciones = []

    for resultado in resultados_comparacion:

        evaluacion = evaluar_seccion_operacional(
            resultado,
            ancho_equipo,
            alto_equipo,
            holgura
        )

        evaluaciones.append(
            evaluacion
        )

    # --------------------------------------------------------
    # RESUMEN
    # --------------------------------------------------------

    total = len(evaluaciones)

    factibles = sum(
        1
        for e in evaluaciones
        if e["estado"] == "Tránsito factible"
    )

    restricciones = (
        total - factibles
    )

    if total > 0:
        porcentaje_factible = (
            factibles / total
        ) * 100.0
    else:
        porcentaje_factible = 0.0

    resumen = {

        "secciones_evaluadas": total,

        "secciones_factibles": factibles,

        "secciones_restringidas": restricciones,

        "porcentaje_factible": porcentaje_factible
    }

    return {
        "evaluaciones": evaluaciones,
        "resumen": resumen
    }


# ============================================================
# CONVERSIÓN A FILAS
# ============================================================

def evaluaciones_operacionales_a_filas(
    evaluaciones
):
    """
    Convierte las evaluaciones operacionales a una estructura
    adecuada para DataFrame.
    """

    filas = []

    for evaluacion in evaluaciones:

        filas.append(
            {
                "Sección":
                    evaluacion["seccion"],

                "Ancho disponible (m)":
                    evaluacion["disponible"]["ancho"],

                "Ancho requerido (m)":
                    evaluacion["requerido"]["ancho"],

                "Margen ancho (m)":
                    evaluacion["margenes"]["ancho"],

                "Altura disponible (m)":
                    evaluacion["disponible"]["altura"],

                "Altura requerida (m)":
                    evaluacion["requerido"]["altura"],

                "Margen altura (m)":
                    evaluacion["margenes"]["altura"],

                "Estado":
                    evaluacion["estado"],

                "Restricción":
                    evaluacion["restriccion"]
            }
        )

    return filas