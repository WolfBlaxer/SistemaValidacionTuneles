import plotly.graph_objects as go

def visualizar_nube(puntos):

    figura = go.Figure()

    figura.add_trace(
        go.Scatter3d(
            x=puntos[:, 0],
            y=puntos[:, 1],
            z=puntos[:, 2],
            mode="markers",
            marker=dict(size=2),
            name="Nube de puntos"
        )
    )

    figura.update_layout(
        title="Nube de puntos de la excavación",
        scene=dict(
            xaxis_title="X",
            yaxis_title="Y",
            zaxis_title="Z",
            aspectmode="data"
        ),
        height=650
    )

    return figura


def visualizar_secciones(secciones):

    figura = go.Figure()

    for seccion in secciones:

        vertices = seccion["vertices"]

        x = [p[0] for p in vertices]
        y = [p[1] for p in vertices]
        z = [p[2] for p in vertices]

        # cerrar sección
        x.append(vertices[0][0])
        y.append(vertices[0][1])
        z.append(vertices[0][2])

        figura.add_trace(
            go.Scatter3d(
                x=x,
                y=y,
                z=z,
                mode="lines+markers",
                name=f"Sección {seccion['id']}"
            )
        )

    figura.update_layout(
        title="Secciones de la excavación",
        scene=dict(
            xaxis_title="X",
            yaxis_title="Y",
            zaxis_title="Z",
            aspectmode="data"
        ),
        height=650
    )

    return figura


# =========================================================
# NUEVA FUNCIÓN: VISUALIZAR TÚNEL
# =========================================================

def visualizar_tunel(secciones, separacion=5.0):

    figura = go.Figure()

    for i, seccion in enumerate(secciones):

        vertices = seccion["vertices"]

        x = [p[0] for p in vertices]
        y = [p[1] for p in vertices]

        # Z artificial para visualizar como túnel
        z = [i * separacion] * len(vertices)

        # Cerrar sección correctamente
        x = x + [x[0]]
        y = y + [y[0]]
        z = z + [z[0]]

        figura.add_trace(
            go.Scatter3d(
                x=x,
                y=y,
                z=z,
                mode="lines",
                line=dict(width=3),
                name=f"Sección {seccion['id']}"
            )
        )

    figura.update_layout(
        title="Visualización tipo túnel",
        scene=dict(
            xaxis_title="X",
            yaxis_title="Y",
            zaxis_title="Progresiva artificial",
            aspectmode="data"
        ),
        height=700
    )

    return figura

# ============================================================
# VISUALIZACIÓN INTEGRADA EN COORDENADAS REALES
# ============================================================

def visualizar_integrado(
    puntos,
    secciones,
    gradiente
):
    """
    Visualiza conjuntamente:

    - Levantamiento
    - Secciones de diseño
    - Gradiente

    Todos los elementos se representan directamente
    en coordenadas mina:

        X = Este
        Y = Norte
        Z = Cota

    No se aplica ningún desplazamiento ni cambio de ejes.
    """

    import numpy as np
    import plotly.graph_objects as go


    figura = go.Figure()


    # ========================================================
    # LEVANTAMIENTO
    # ========================================================

    puntos = np.asarray(
        puntos,
        dtype=float
    )

    if (
        puntos.ndim != 2
        or puntos.shape[1] < 3
    ):

        raise ValueError(
            "El levantamiento debe tener coordenadas X, Y, Z."
        )


    figura.add_trace(
        go.Scatter3d(
            x=puntos[:, 0],   # Este
            y=puntos[:, 1],   # Norte
            z=puntos[:, 2],   # Cota

            mode="markers",

            name="Levantamiento",

            marker=dict(
                size=2,
                opacity=0.55
            ),

            hovertemplate=(
                "LEVANTAMIENTO"
                "<br>Este: %{x:.3f}"
                "<br>Norte: %{y:.3f}"
                "<br>Cota: %{z:.3f}"
                "<extra></extra>"
            )
        )
    )


    # ========================================================
    # SECCIONES DE DISEÑO
    # ========================================================

    primera_seccion = True

    for seccion in secciones:

        vertices = np.asarray(
            seccion["vertices"],
            dtype=float
        )

        if (
            vertices.ndim != 2
            or vertices.shape[1] < 3
            or len(vertices) < 2
        ):

            continue


        # ----------------------------------------------------
        # Cerrar contorno si es necesario
        # ----------------------------------------------------

        if not np.allclose(
            vertices[0],
            vertices[-1]
        ):

            vertices = np.vstack(
                (
                    vertices,
                    vertices[0]
                )
            )


        numero = seccion.get(
            "id",
            "N/D"
        )


        figura.add_trace(
            go.Scatter3d(
                x=vertices[:, 0],   # Este
                y=vertices[:, 1],   # Norte
                z=vertices[:, 2],   # Cota

                mode="lines",

                name="Diseño"
                if primera_seccion
                else f"Sección {numero}",

                legendgroup="diseno",

                showlegend=primera_seccion,

                line=dict(
                    width=5
                ),

                hovertemplate=(
                    f"DISEÑO - SECCIÓN {numero}"
                    "<br>Este: %{x:.3f}"
                    "<br>Norte: %{y:.3f}"
                    "<br>Cota: %{z:.3f}"
                    "<extra></extra>"
                )
            )
        )

        primera_seccion = False


    # ========================================================
    # GRADIENTE
    # ========================================================

    gradiente = np.asarray(
        gradiente,
        dtype=float
    )


    if (
        gradiente.ndim != 2
        or gradiente.shape[1] < 3
    ):

        raise ValueError(
            "El gradiente debe contener coordenadas X, Y, Z."
        )


    figura.add_trace(
        go.Scatter3d(
            x=gradiente[:, 0],   # Este
            y=gradiente[:, 1],   # Norte
            z=gradiente[:, 2],   # Cota

            mode="lines+markers",

            name="Gradiente",

            line=dict(
                width=6
            ),

            marker=dict(
                size=4
            ),

            hovertemplate=(
                "GRADIENTE"
                "<br>Este: %{x:.3f}"
                "<br>Norte: %{y:.3f}"
                "<br>Cota: %{z:.3f}"
                "<extra></extra>"
            )
        )
    )


    # ========================================================
    # CONFIGURACIÓN DE ESCENA
    # ========================================================

    figura.update_layout(

        title=(
            "Levantamiento + Diseño + Gradiente"
        ),

        scene=dict(

            xaxis=dict(
                title="Este (X)"
            ),

            yaxis=dict(
                title="Norte (Y)"
            ),

            zaxis=dict(
                title="Cota (Z)"
            ),

            # MUY IMPORTANTE:
            # mantiene la proporción real X-Y-Z
            aspectmode="data"
        ),

        legend=dict(
            title="Información"
        ),

        margin=dict(
            l=0,
            r=0,
            t=50,
            b=0
        )
    )


    return figura

# ============================================================
# VISUALIZACIÓN OPERACIONAL POR SECCIÓN
# ============================================================

def visualizar_seccion_operacional(
    seccion_diseno,
    contorno_real,
    resultado_comparacion,
    evaluacion_operacional
):
    """
    Visualiza una sección transversal mostrando:

    - Contorno de diseño
    - Contorno real del levantamiento
    - Equipo simplificado
    - Envolvente mínima requerida

    Los contornos originales 3D se proyectan al plano
    transversal local de la sección.
    """

    import numpy as np
    import plotly.graph_objects as go


    # ========================================================
    # IDENTIFICACIÓN
    # ========================================================

    numero_seccion = resultado_comparacion.get(
        "seccion",
        "N/D"
    )


    # ========================================================
    # EXTRAER VÉRTICES ORIGINALES
    # ========================================================

    vertices_diseno = np.asarray(
        seccion_diseno["vertices"],
        dtype=float
    )

    vertices_real = np.asarray(
        contorno_real["vertices"],
        dtype=float
    )


    # ========================================================
    # VALIDAR
    # ========================================================

    if (
        vertices_diseno.ndim != 2
        or vertices_diseno.shape[0] < 3
        or vertices_diseno.shape[1] < 3
    ):
        raise ValueError(
            "La sección de diseño no contiene "
            "coordenadas 3D válidas."
        )

    if (
        vertices_real.ndim != 2
        or vertices_real.shape[0] < 3
        or vertices_real.shape[1] < 3
    ):
        raise ValueError(
            "El contorno real no contiene "
            "coordenadas 3D válidas."
        )


    # ========================================================
    # NORMAL DE LA SECCIÓN
    # ========================================================

    orientacion = resultado_comparacion.get(
        "orientacion",
        {}
    )

    normal = orientacion.get(
        "normal",
        None
    )


    if normal is None:

        normal = np.array(
            [
                -0.5,
                -0.866025403784,
                0.0
            ],
            dtype=float
        )

    else:

        normal = np.asarray(
            normal,
            dtype=float
        )


    norma_normal = np.linalg.norm(
        normal
    )

    if norma_normal == 0:

        raise ValueError(
            "La normal de la sección no es válida."
        )


    normal = (
        normal / norma_normal
    )


    # ========================================================
    # BASE LOCAL
    # ========================================================

    eje_vertical = np.array(
        [0.0, 0.0, 1.0],
        dtype=float
    )


    eje_horizontal = np.cross(
        eje_vertical,
        normal
    )


    norma_horizontal = np.linalg.norm(
        eje_horizontal
    )

    if norma_horizontal == 0:

        raise ValueError(
            "No fue posible determinar el eje "
            "horizontal de la sección."
        )


    eje_horizontal = (
        eje_horizontal / norma_horizontal
    )


    # ========================================================
    # ORIGEN COMÚN
    # ========================================================

    origen = np.mean(
        vertices_diseno[:, :3],
        axis=0
    )


    # ========================================================
    # PROYECCIÓN
    # ========================================================

    def proyectar(vertices):

        relativos = (
            vertices[:, :3]
            - origen
        )

        u = (
            relativos
            @ eje_horizontal
        )

        # Z se mantiene como dirección vertical real
        v = vertices[:, 2]

        return u, v


    u_diseno, v_diseno = proyectar(
        vertices_diseno
    )

    u_real, v_real = proyectar(
        vertices_real
    )


    # ========================================================
    # REFERENCIA VERTICAL
    # ========================================================

    piso_real = float(
        np.min(v_real)
    )


    v_diseno = (
        v_diseno - piso_real
    )

    v_real = (
        v_real - piso_real
    )


    # ========================================================
    # CENTRAR HORIZONTALMENTE SEGÚN LEVANTAMIENTO
    # ========================================================

    centro_real = (
        np.min(u_real)
        + np.max(u_real)
    ) / 2.0


    u_diseno = (
        u_diseno - centro_real
    )

    u_real = (
        u_real - centro_real
    )


    # ========================================================
    # DATOS DEL EQUIPO
    # ========================================================

    ancho_equipo = float(
        evaluacion_operacional[
            "equipo"
        ]["ancho"]
    )

    alto_equipo = float(
        evaluacion_operacional[
            "equipo"
        ]["alto"]
    )

    holgura = float(
        evaluacion_operacional[
            "equipo"
        ]["holgura"]
    )


    ancho_requerido = float(
        evaluacion_operacional[
            "requerido"
        ]["ancho"]
    )

    altura_requerida = float(
        evaluacion_operacional[
            "requerido"
        ]["altura"]
    )


    estado = (
        evaluacion_operacional[
            "estado"
        ]
    )

    restriccion = (
        evaluacion_operacional[
            "restriccion"
        ]
    )


    # ========================================================
    # RECTÁNGULO DEL EQUIPO
    # ========================================================

    mitad_equipo = (
        ancho_equipo / 2.0
    )


    equipo_u = [
        -mitad_equipo,
        mitad_equipo,
        mitad_equipo,
        -mitad_equipo,
        -mitad_equipo
    ]

    equipo_v = [
        0.0,
        0.0,
        alto_equipo,
        alto_equipo,
        0.0
    ]


    # ========================================================
    # ENVOLVENTE REQUERIDA
    # ========================================================

    mitad_requerida = (
        ancho_requerido / 2.0
    )


    envolvente_u = [
        -mitad_requerida,
        mitad_requerida,
        mitad_requerida,
        -mitad_requerida,
        -mitad_requerida
    ]

    envolvente_v = [
        0.0,
        0.0,
        altura_requerida,
        altura_requerida,
        0.0
    ]


    # ========================================================
    # FIGURA
    # ========================================================

    figura = go.Figure()


    # --------------------------------------------------------
    # DISEÑO
    # --------------------------------------------------------

    figura.add_trace(
        go.Scatter(
            x=u_diseno,
            y=v_diseno,

            mode="lines",

            name="Diseño",

            line=dict(
                width=3
            )
        )
    )


    # --------------------------------------------------------
    # LEVANTAMIENTO
    # --------------------------------------------------------

    figura.add_trace(
        go.Scatter(
            x=u_real,
            y=v_real,

            mode="lines+markers",

            name="Levantamiento",

            line=dict(
                width=3
            ),

            marker=dict(
                size=4
            )
        )
    )


    # --------------------------------------------------------
    # ENVOLVENTE REQUERIDA
    # --------------------------------------------------------

    figura.add_trace(
        go.Scatter(
            x=envolvente_u,
            y=envolvente_v,

            mode="lines",

            name="Espacio requerido",

            line=dict(
                width=2,
                dash="dash"
            ),

            hovertemplate=(
                "ESPACIO REQUERIDO"
                f"<br>Ancho: {ancho_requerido:.2f} m"
                f"<br>Altura: {altura_requerida:.2f} m"
                f"<br>Holgura: {holgura:.2f} m"
                "<extra></extra>"
            )
        )
    )


    # --------------------------------------------------------
    # EQUIPO
    # --------------------------------------------------------

    figura.add_trace(
        go.Scatter(
            x=equipo_u,
            y=equipo_v,

            mode="lines",

            fill="toself",

            name="Equipo",

            line=dict(
                width=3
            ),

            hovertemplate=(
                "EQUIPO"
                f"<br>Ancho: {ancho_equipo:.2f} m"
                f"<br>Altura: {alto_equipo:.2f} m"
                "<extra></extra>"
            )
        )
    )


    # ========================================================
    # CONFIGURACIÓN
    # ========================================================

    figura.update_layout(

        title=(
            f"Sección {numero_seccion} — "
            f"{estado}"
        ),

        xaxis=dict(
            title="Horizontal local (m)",
            scaleanchor="y",
            scaleratio=1
        ),

        yaxis=dict(
            title="Altura relativa (m)"
        ),

        hovermode="closest",

        legend=dict(
            title="Elementos"
        ),

        margin=dict(
            l=40,
            r=40,
            t=70,
            b=40
        )
    )


    figura.add_annotation(

        x=0.5,
        y=1.08,

        xref="paper",
        yref="paper",

        text=(
            f"<b>{estado}</b> — "
            f"{restriccion}"
        ),

        showarrow=False
    )


    return figura