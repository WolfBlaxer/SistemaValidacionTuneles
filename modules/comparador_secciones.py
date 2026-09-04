import numpy as np


# ============================================================
# CONFIGURACIÓN
# ============================================================

SECCIONES_EXCLUIDAS = {1, 2, 3, 4}


# ============================================================
# FUNCIONES GEOMÉTRICAS
# ============================================================

def _convertir_vertices(vertices):
    """
    Convierte una lista de vértices a un ndarray Nx3.

    Acepta:
        [(x, y, z), ...]

    Retorna:
        np.ndarray shape (N, 3)
    """

    puntos = np.asarray(vertices, dtype=float)

    if puntos.ndim != 2 or puntos.shape[1] < 3:
        raise ValueError(
            "Los vértices deben tener formato [(x, y, z), ...]"
        )

    return puntos[:, :3]


def _normalizar_vector(vector):
    """
    Normaliza un vector 3D.
    """

    vector = np.asarray(vector, dtype=float)

    norma = np.linalg.norm(vector)

    if norma < 1e-12:
        raise ValueError("No se puede normalizar un vector de magnitud cero.")

    return vector / norma


def _obtener_base_seccion(vertices):
    """
    Obtiene un punto de referencia de la sección.
    """

    puntos = _convertir_vertices(vertices)

    return np.mean(puntos, axis=0)


# ============================================================
# SISTEMA LOCAL DE LA SECCIÓN
# ============================================================

def _crear_sistema_seccion(normal):
    """
    Crea un sistema de coordenadas local para la sección.

    normal:
        vector normal/extrusión de la sección.

    Retorna:
        n = normal normalizada
        u = eje horizontal de la sección
        v = eje vertical Z

    Como las secciones están orientadas verticalmente,
    se utiliza Z como eje vertical.
    """

    n = _normalizar_vector(normal)

    # Eje vertical global
    v = np.array([0.0, 0.0, 1.0])

    # Eje horizontal de la sección:
    # perpendicular al normal y al eje vertical.
    u = np.cross(v, n)

    u_norm = np.linalg.norm(u)

    if u_norm < 1e-12:
        raise ValueError(
            "La normal de la sección no permite construir "
            "un sistema local válido."
        )

    u = u / u_norm

    return n, u, v


def _proyectar_a_seccion(vertices, origen, eje_u, eje_v):
    """
    Proyecta puntos 3D al sistema local 2D de la sección.

    Retorna:
        coordenadas Nx2 -> [u, v]
    """

    puntos = _convertir_vertices(vertices)

    relativos = puntos - origen

    u = relativos @ eje_u
    v = relativos @ eje_v

    return np.column_stack((u, v))


# ============================================================
# MÉTRICAS 2D
# ============================================================

def _area_poligono_2d(puntos):
    """
    Área mediante fórmula del polígono (Shoelace).
    """

    puntos = np.asarray(puntos, dtype=float)

    if len(puntos) < 3:
        return 0.0

    x = puntos[:, 0]
    y = puntos[:, 1]

    return 0.5 * abs(
        np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))
    )


def _perimetro_2d(puntos):
    """
    Perímetro de un polígono cerrado.
    """

    puntos = np.asarray(puntos, dtype=float)

    if len(puntos) < 2:
        return 0.0

    siguientes = np.roll(puntos, -1, axis=0)

    distancias = np.linalg.norm(
        siguientes - puntos,
        axis=1
    )

    return float(np.sum(distancias))


def _dimensiones_2d(puntos):
    """
    Obtiene ancho y altura del contorno en coordenadas locales.
    """

    puntos = np.asarray(puntos, dtype=float)

    ancho = float(
        np.max(puntos[:, 0]) -
        np.min(puntos[:, 0])
    )

    altura = float(
        np.max(puntos[:, 1]) -
        np.min(puntos[:, 1])
    )

    return ancho, altura


def _centroide_2d(puntos):
    """
    Centro geométrico aproximado mediante promedio de vértices.
    """

    puntos = np.asarray(puntos, dtype=float)

    if len(puntos) == 0:
        return np.array([0.0, 0.0])

    return np.mean(puntos, axis=0)


# ============================================================
# DISTANCIA ENTRE CONTORNOS
# ============================================================

def _distancias_punto_a_contorno(puntos_a, puntos_b):
    """
    Calcula para cada punto de A la distancia mínima
    a los puntos del contorno B.

    Nota:
    Se utiliza distancia entre vértices/muestras del contorno.
    Posteriormente puede reemplazarse por distancia
    punto-segmento si queremos mayor precisión geométrica.
    """

    a = np.asarray(puntos_a, dtype=float)
    b = np.asarray(puntos_b, dtype=float)

    if len(a) == 0 or len(b) == 0:
        return np.array([])

    distancias = []

    for punto in a:

        diferencias = b - punto

        dist = np.linalg.norm(
            diferencias,
            axis=1
        )

        distancias.append(
            np.min(dist)
        )

    return np.asarray(distancias)


def _calcular_distancias_contornos(puntos_diseno, puntos_real):
    """
    Calcula las distancias bidireccionales entre contornos.

    Se toma la combinación de:

        diseño -> real
        real -> diseño

    para evitar que el resultado dependa exclusivamente
    de la densidad de puntos de uno de los contornos.
    """

    d1 = _distancias_punto_a_contorno(
        puntos_diseno,
        puntos_real
    )

    d2 = _distancias_punto_a_contorno(
        puntos_real,
        puntos_diseno
    )

    distancias = np.concatenate([d1, d2])

    if len(distancias) == 0:
        return {
            "minima": 0.0,
            "maxima": 0.0,
            "promedio": 0.0,
            "mediana": 0.0
        }

    return {
        "minima": float(np.min(distancias)),
        "maxima": float(np.max(distancias)),
        "promedio": float(np.mean(distancias)),
        "mediana": float(np.median(distancias))
    }


# ============================================================
# MÉTRICAS DE UN CONTORNO
# ============================================================

def _calcular_metricas_contorno(vertices, origen, eje_u, eje_v):
    """
    Calcula las métricas geométricas de un contorno.
    """

    puntos_2d = _proyectar_a_seccion(
        vertices,
        origen,
        eje_u,
        eje_v
    )

    area = _area_poligono_2d(puntos_2d)

    perimetro = _perimetro_2d(puntos_2d)

    ancho, altura = _dimensiones_2d(puntos_2d)

    centroide = _centroide_2d(puntos_2d)

    return {
        "area": float(area),
        "perimetro": float(perimetro),
        "ancho": float(ancho),
        "altura": float(altura),
        "centroide_u": float(centroide[0]),
        "centroide_v": float(centroide[1]),
        "vertices": int(len(vertices))
    }


# ============================================================
# COMPARACIÓN DE UNA SECCIÓN
# ============================================================

def comparar_seccion(
    seccion_diseno,
    contorno_real,
    normal
):
    """
    Compara una sección de diseño contra su contorno
    correspondiente del levantamiento.

    Parámetros
    ----------
    seccion_diseno : dict
        Debe contener:
            vertices

    contorno_real : dict
        Debe contener:
            vertices

    normal : array-like
        Vector de extrusión/orientación de la sección.

    Retorna
    -------
    dict
        Resultado completo de la comparación.
    """

    vertices_diseno = _convertir_vertices(
        seccion_diseno["vertices"]
    )

    vertices_real = _convertir_vertices(
        contorno_real["vertices"]
    )

    # --------------------------------------------------------
    # SISTEMA LOCAL
    # --------------------------------------------------------

    origen = np.mean(
        vertices_diseno,
        axis=0
    )

    normal, eje_u, eje_v = _crear_sistema_seccion(
        normal
    )

    # --------------------------------------------------------
    # PROYECCIÓN
    # --------------------------------------------------------

    puntos_diseno_2d = _proyectar_a_seccion(
        vertices_diseno,
        origen,
        eje_u,
        eje_v
    )

    puntos_real_2d = _proyectar_a_seccion(
        vertices_real,
        origen,
        eje_u,
        eje_v
    )

    # --------------------------------------------------------
    # MÉTRICAS
    # --------------------------------------------------------

    metricas_diseno = _calcular_metricas_contorno(
        vertices_diseno,
        origen,
        eje_u,
        eje_v
    )

    metricas_real = _calcular_metricas_contorno(
        vertices_real,
        origen,
        eje_u,
        eje_v
    )

    # --------------------------------------------------------
    # DIFERENCIAS
    # --------------------------------------------------------

    diferencia_area = (
        metricas_real["area"] -
        metricas_diseno["area"]
    )

    porcentaje_area = 0.0

    if metricas_diseno["area"] > 0:
        porcentaje_area = (
            metricas_real["area"] /
            metricas_diseno["area"]
        ) * 100.0

    diferencia_altura = (
        metricas_real["altura"] -
        metricas_diseno["altura"]
    )

    diferencia_ancho = (
        metricas_real["ancho"] -
        metricas_diseno["ancho"]
    )

    diferencia_perimetro = (
        metricas_real["perimetro"] -
        metricas_diseno["perimetro"]
    )

    # --------------------------------------------------------
    # DISTANCIA ENTRE CONTORNOS
    # --------------------------------------------------------

    distancias = _calcular_distancias_contornos(
        puntos_diseno_2d,
        puntos_real_2d
    )

    # --------------------------------------------------------
    # CENTROIDES
    # --------------------------------------------------------

    centroide_diseno = np.array([
        metricas_diseno["centroide_u"],
        metricas_diseno["centroide_v"]
    ])

    centroide_real = np.array([
        metricas_real["centroide_u"],
        metricas_real["centroide_v"]
    ])

    distancia_centroides = np.linalg.norm(
        centroide_real -
        centroide_diseno
    )

    # --------------------------------------------------------
    # RESULTADO
    # --------------------------------------------------------

    return {
        "seccion": seccion_diseno.get(
            "id",
            None
        ),

        "orientacion": {
            "normal_x": float(normal[0]),
            "normal_y": float(normal[1]),
            "normal_z": float(normal[2])
        },

        "diseno": {
            "area": metricas_diseno["area"],
            "perimetro": metricas_diseno["perimetro"],
            "altura": metricas_diseno["altura"],
            "ancho": metricas_diseno["ancho"],
            "vertices": metricas_diseno["vertices"],
            "centroide_u": metricas_diseno["centroide_u"],
            "centroide_v": metricas_diseno["centroide_v"]
        },

        "levantamiento": {
            "area": metricas_real["area"],
            "perimetro": metricas_real["perimetro"],
            "altura": metricas_real["altura"],
            "ancho": metricas_real["ancho"],
            "vertices": metricas_real["vertices"],
            "centroide_u": metricas_real["centroide_u"],
            "centroide_v": metricas_real["centroide_v"]
        },

        "diferencias": {
            "area": float(diferencia_area),
            "porcentaje_area": float(porcentaje_area),
            "altura": float(diferencia_altura),
            "ancho": float(diferencia_ancho),
            "perimetro": float(diferencia_perimetro),
            "distancia_centroides": float(
                distancia_centroides
            )
        },

        "distancias": {
            "minima": distancias["minima"],
            "maxima": distancias["maxima"],
            "promedio": distancias["promedio"],
            "mediana": distancias["mediana"]
        }
    }


# ============================================================
# COMPARACIÓN COMPLETA
# ============================================================

def comparar_secciones(
    secciones_diseno,
    contornos_reales,
    normales=None,
    excluir=None
):
    """
    Compara todas las secciones de diseño con sus
    respectivos contornos de levantamiento.

    Parámetros
    ----------
    secciones_diseno : list
        Lista de secciones de diseño.

    contornos_reales : list
        Lista de contornos reales.

    normales : list, opcional
        Lista de normales correspondientes a las secciones.

        Si no se entrega, se utiliza:

            [-0.5, -0.866, 0.0]

        que corresponde a la orientación actual
        del proyecto.

    excluir : set, opcional
        IDs de secciones que no serán analizadas.

    Retorna
    -------
    dict
        {
            "resultados": [...],
            "resumen": {...}
        }
    """

    if excluir is None:
        excluir = SECCIONES_EXCLUIDAS

    # --------------------------------------------------------
    # VALIDACIONES
    # --------------------------------------------------------

    if len(secciones_diseno) != len(contornos_reales):
        raise ValueError(
            "La cantidad de secciones de diseño "
            "no coincide con la cantidad de contornos reales."
        )

    # --------------------------------------------------------
    # NORMALES
    # --------------------------------------------------------

    if normales is None:

        normal_default = np.array([
            -0.5,
            -0.866025403784,
            0.0
        ])

        normales = [
            normal_default
            for _ in secciones_diseno
        ]

    if len(normales) != len(secciones_diseno):
        raise ValueError(
            "La cantidad de normales debe coincidir "
            "con la cantidad de secciones."
        )

    # --------------------------------------------------------
    # RESULTADOS
    # --------------------------------------------------------

    resultados = []

    for i, (
        seccion_diseno,
        contorno_real,
        normal
    ) in enumerate(
        zip(
            secciones_diseno,
            contornos_reales,
            normales
        )
    ):

        numero_seccion = seccion_diseno.get(
            "id",
            i + 1
        )

        if numero_seccion in excluir:
            continue

        resultado = comparar_seccion(
            seccion_diseno,
            contorno_real,
            normal
        )

        resultados.append(
            resultado
        )

    # --------------------------------------------------------
    # RESUMEN
    # --------------------------------------------------------

    resumen = generar_resumen(
        resultados
    )

    return {
        "resultados": resultados,
        "resumen": resumen
    }


# ============================================================
# RESUMEN GENERAL
# ============================================================

def generar_resumen(resultados):
    """
    Genera estadísticas generales de las secciones analizadas.
    """

    if not resultados:

        return {
            "secciones_analizadas": 0,
            "area_diseno_promedio": 0.0,
            "area_real_promedio": 0.0,
            "diferencia_area_promedio": 0.0,
            "distancia_promedio": 0.0
        }

    areas_diseno = [
        r["diseno"]["area"]
        for r in resultados
    ]

    areas_real = [
        r["levantamiento"]["area"]
        for r in resultados
    ]

    diferencias_area = [
        r["diferencias"]["area"]
        for r in resultados
    ]

    distancias = [
        r["distancias"]["promedio"]
        for r in resultados
    ]

    return {
        "secciones_analizadas": len(resultados),

        "area_diseno_promedio": float(
            np.mean(areas_diseno)
        ),

        "area_real_promedio": float(
            np.mean(areas_real)
        ),

        "diferencia_area_promedio": float(
            np.mean(diferencias_area)
        ),

        "distancia_promedio": float(
            np.mean(distancias)
        )
    }


# ============================================================
# CONVERSIÓN A TABLA
# ============================================================

def resultados_a_filas(resultados):
    """
    Convierte los resultados estructurados a una lista
    de diccionarios plana, útil para pandas/DataFrame
    y posteriormente Streamlit.
    """

    filas = []

    for r in resultados:

        filas.append({
            "Sección": r["seccion"],

            "Área diseño (m²)": r["diseno"]["area"],
            "Área real (m²)": r["levantamiento"]["area"],
            "Diferencia área (m²)": r["diferencias"]["area"],
            "Área real / diseño (%)":
                r["diferencias"]["porcentaje_area"],

            "Altura diseño (m)":
                r["diseno"]["altura"],
            "Altura real (m)":
                r["levantamiento"]["altura"],
            "Diferencia altura (m)":
                r["diferencias"]["altura"],

            "Ancho diseño (m)":
                r["diseno"]["ancho"],
            "Ancho real (m)":
                r["levantamiento"]["ancho"],
            "Diferencia ancho (m)":
                r["diferencias"]["ancho"],

            "Perímetro diseño (m)":
                r["diseno"]["perimetro"],
            "Perímetro real (m)":
                r["levantamiento"]["perimetro"],
            "Diferencia perímetro (m)":
                r["diferencias"]["perimetro"],

            "Distancia mínima (m)":
                r["distancias"]["minima"],
            "Distancia máxima (m)":
                r["distancias"]["maxima"],
            "Distancia promedio (m)":
                r["distancias"]["promedio"],
            "Distancia mediana (m)":
                r["distancias"]["mediana"]
        })

    return filas