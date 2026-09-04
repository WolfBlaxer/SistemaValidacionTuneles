# ============================================================
# GENERADOR DE RESULTADOS Y REPORTES
# ============================================================


def integrar_resultados(
    resultados_geometricos,
    evaluaciones_operacionales
):
    """
    Integra los resultados geométricos y operacionales
    por número de sección.

    Retorna una lista de diccionarios preparada para
    visualización y exportación.
    """

    filas = []

    evaluaciones_por_seccion = {
        evaluacion["seccion"]: evaluacion
        for evaluacion in evaluaciones_operacionales
    }


    for resultado in resultados_geometricos:

        numero_seccion = resultado.get(
            "seccion"
        )


        evaluacion = evaluaciones_por_seccion.get(
            numero_seccion
        )


        diseno = resultado.get(
            "diseno",
            {}
        )

        levantamiento = resultado.get(
            "levantamiento",
            {}
        )

        diferencias = resultado.get(
            "diferencias",
            {}
        )

        distancias = resultado.get(
            "distancias",
            {}
        )


        fila = {

            "Sección": numero_seccion,

            # ------------------------------------------------
            # DISEÑO
            # ------------------------------------------------

            "Área diseño (m²)":
                diseno.get("area"),

            "Ancho diseño (m)":
                diseno.get("ancho"),

            "Altura diseño (m)":
                diseno.get("altura"),


            # ------------------------------------------------
            # LEVANTAMIENTO
            # ------------------------------------------------

            "Área real (m²)":
                levantamiento.get("area"),

            "Ancho real (m)":
                levantamiento.get("ancho"),

            "Altura real (m)":
                levantamiento.get("altura"),


            # ------------------------------------------------
            # DIFERENCIAS
            # ------------------------------------------------

            "Diferencia área (m²)":
                diferencias.get("area"),

            "Área real respecto diseño (%)":
                diferencias.get("porcentaje_area"),

            "Diferencia ancho (m)":
                diferencias.get("ancho"),

            "Diferencia altura (m)":
                diferencias.get("altura"),

            "Distancia promedio contornos (m)":
                distancias.get("promedio"),
        }


        # ====================================================
        # DATOS OPERACIONALES
        # ====================================================

        if evaluacion is not None:

            fila.update({

                "Ancho requerido (m)":
                    evaluacion[
                        "requerido"
                    ]["ancho"],

                "Altura requerida (m)":
                    evaluacion[
                        "requerido"
                    ]["altura"],

                "Margen ancho (m)":
                    evaluacion[
                        "margenes"
                    ]["ancho"],

                "Margen altura (m)":
                    evaluacion[
                        "margenes"
                    ]["altura"],

                "Estado operacional":
                    evaluacion["estado"],

                "Restricción":
                    evaluacion["restriccion"]

            })

        else:

            fila.update({

                "Ancho requerido (m)": None,
                "Altura requerida (m)": None,

                "Margen ancho (m)": None,
                "Margen altura (m)": None,

                "Estado operacional":
                    "Sin evaluación",

                "Restricción":
                    "Sin evaluación"
            })


        filas.append(
            fila
        )


    return filas


# ============================================================
# RESUMEN FINAL
# ============================================================

def generar_resumen_final(
    resultados_geometricos,
    evaluaciones_operacionales
):
    """
    Genera indicadores generales para el reporte final.
    """

    total_secciones = len(
        resultados_geometricos
    )


    if total_secciones == 0:

        return {
            "secciones_analizadas": 0,
            "area_real_promedio": 0.0,
            "distancia_promedio": 0.0,
            "secciones_factibles": 0,
            "secciones_restringidas": 0,
            "factibilidad_porcentaje": 0.0
        }


    # ========================================================
    # ÁREA REAL PROMEDIO
    # ========================================================

    areas_reales = [

        resultado[
            "levantamiento"
        ]["area"]

        for resultado
        in resultados_geometricos
    ]


    area_real_promedio = (
        sum(areas_reales)
        / len(areas_reales)
    )


    # ========================================================
    # DISTANCIA PROMEDIO ENTRE CONTORNOS
    # ========================================================

    distancias = [

        resultado[
            "distancias"
        ]["promedio"]

        for resultado
        in resultados_geometricos
    ]


    distancia_promedio = (
        sum(distancias)
        / len(distancias)
    )


    # ========================================================
    # EVALUACIÓN OPERACIONAL
    # ========================================================

    factibles = sum(
        1
        for evaluacion
        in evaluaciones_operacionales
        if evaluacion["estado"]
        == "Tránsito factible"
    )


    restringidas = sum(
        1
        for evaluacion
        in evaluaciones_operacionales
        if evaluacion["estado"]
        != "Tránsito factible"
    )


    total_evaluadas = len(
        evaluaciones_operacionales
    )


    if total_evaluadas > 0:

        factibilidad = (
            factibles
            / total_evaluadas
            * 100.0
        )

    else:

        factibilidad = 0.0


    return {

        "secciones_analizadas":
            total_secciones,

        "area_real_promedio":
            area_real_promedio,

        "distancia_promedio":
            distancia_promedio,

        "secciones_factibles":
            factibles,

        "secciones_restringidas":
            restringidas,

        "factibilidad_porcentaje":
            factibilidad
    }