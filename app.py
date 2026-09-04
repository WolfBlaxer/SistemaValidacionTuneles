import streamlit as st
import tempfile
import os
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from modules.dxf_reader_puntos import leer_nube_puntos_dxf
from modules._dxf_reader_secciones import leer_secciones_dxf
from modules.dxf_reader_gradiente import leer_gradiente_dxf

from modules.dxf_reader_contornos_por_seccion import (
    leer_contornos_por_seccion_dxf
)

from modules.visualization import (
    visualizar_nube,
    visualizar_tunel,
    visualizar_integrado,
    visualizar_seccion_operacional
)

from modules.comparador_secciones import (
    comparar_secciones
)

from modules.evaluador_desviaciones import (
    evaluar_desviaciones,
    evaluaciones_a_filas
)

from modules.evaluador_operacional import (
    evaluar_operacion,
    evaluaciones_operacionales_a_filas
)

from modules.generador_reportes import (
    integrar_resultados,
    generar_resumen_final
)




# =========================================================
# CONFIGURACIÓN
# =========================================================

st.set_page_config(
    page_title="Sistema de Análisis de Túneles",
    page_icon="⛏️",
    layout="wide"
)


# =========================================================
# ESTILO
# =========================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #17252F;
        color: #E8EEF2;
    }

    [data-testid="stSidebar"] {
        background-color: #0F3D3E;
    }

    [data-testid="stSidebar"] * {
        color: #F2F5F5;
    }

    h1, h2, h3 {
        color: #E8EEF2;
    }

    .card {
        background-color: #243642;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #38505D;
        margin-bottom: 15px;
    }

    .metric-title {
        font-size: 14px;
        color: #AFC2CC;
    }

    .metric-value {
        font-size: 28px;
        font-weight: bold;
        color: #F1F5F7;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# FUNCIÓN AUXILIAR
# VISUALIZACIÓN DE PERFILES DE DISEÑO
# =========================================================

def visualizar_secciones_diseno(secciones):
    """
    Visualiza las secciones de diseño como perfiles
    transversales cerrados en 3D.

    Cada sección debe contener:

        {
            "id": ...,
            "vertices": [(x, y, z), ...]
        }

    Las coordenadas originales se mantienen sin
    desplazamientos artificiales.
    """

    figura = go.Figure()

    for i, seccion in enumerate(secciones):

        vertices = seccion.get("vertices", [])

        if not vertices:
            continue

        puntos = np.asarray(
            vertices,
            dtype=float
        )

        if puntos.ndim != 2 or puntos.shape[1] < 3:
            continue

        puntos = puntos[:, :3]

        # -------------------------------------------------
        # Cerrar el perfil
        # -------------------------------------------------

        if not np.allclose(
            puntos[0],
            puntos[-1]
        ):
            puntos = np.vstack(
                [puntos, puntos[0]]
            )

        numero = seccion.get(
            "id",
            i + 1
        )

        figura.add_trace(
            go.Scatter3d(
                x=puntos[:, 0],
                y=puntos[:, 1],
                z=puntos[:, 2],
                mode="lines",
                name=f"Sección {numero}",
                line=dict(
                    width=4
                ),
                hovertemplate=(
                    f"Sección {numero}"
                    "<br>X: %{x:.3f}"
                    "<br>Y: %{y:.3f}"
                    "<br>Z: %{z:.3f}"
                    "<extra></extra>"
                )
            )
        )

    figura.update_layout(
        title="Perfiles de diseño del túnel",
        scene=dict(
            xaxis_title="Este (X)",
            yaxis_title="Norte (Y)",
            zaxis_title="Cota (Z)",
            aspectmode="data"
        ),
        legend=dict(
            title="Secciones"
        ),
        margin=dict(
            l=0,
            r=0,
            t=50,
            b=0
        )
    )

    return figura


# =========================================================
# FUNCIÓN AUXILIAR
# NORMALIZAR EVALUACIONES
# =========================================================

def obtener_lista_evaluaciones(evaluaciones):
    """
    Normaliza la estructura devuelta por evaluar_desviaciones().

    Permite trabajar tanto si el módulo devuelve directamente:

        [...]

    como si devuelve:

        {
            "evaluaciones": [...],
            "resumen": {...}
        }
    """

    if isinstance(evaluaciones, dict):

        if "evaluaciones" in evaluaciones:

            return evaluaciones["evaluaciones"]

        # Compatibilidad adicional
        if "resultados" in evaluaciones:

            return evaluaciones["resultados"]

    if isinstance(evaluaciones, list):

        return evaluaciones

    raise TypeError(
        "La estructura de evaluaciones de desviaciones "
        "no corresponde a una lista ni contiene la clave "
        "'evaluaciones'."
    )


# =========================================================
# MENÚ
# =========================================================

st.sidebar.title("⛏️ Sistema de Túneles")

st.sidebar.markdown(
    "### Análisis geométrico y operacional"
)

st.sidebar.divider()

opcion = st.sidebar.radio(
    "Seleccione una opción:",
    [
        "Inicio",
        "Carga de datos",
        "Visualización",
        "Análisis geométrico",
        "Evaluación operacional",
        "Resultados y reportes"
    ]
)


# =========================================================
# INICIO
# =========================================================

if opcion == "Inicio":

    st.title(
        "Sistema Inteligente para el Análisis "
        "Geométrico y Operacional de Túneles Mineros"
    )

    st.markdown(
        """
        ### Prototipo académico

        Sistema orientado al procesamiento de información
        tridimensional de excavaciones subterráneas mediante
        archivos DXF, permitiendo analizar su geometría y
        evaluar posibles restricciones operacionales.
        """
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            """
            <div class="card">
            <div class="metric-title">
            FORMATO DE DATOS
            </div>
            <div class="metric-value">
            DXF
            </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            """
            <div class="card">
            <div class="metric-title">
            PROCESAMIENTO
            </div>
            <div class="metric-value">
            Python
            </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            """
            <div class="card">
            <div class="metric-title">
            VISUALIZACIÓN
            </div>
            <div class="metric-value">
            3D
            </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.subheader("Flujo general")

    st.write(
        """
        1. Carga de información.
        2. Procesamiento y validación.
        3. Análisis geométrico.
        4. Comparación diseño / levantamiento.
        5. Evaluación de desviaciones.
        6. Evaluación operacional simplificada.
        7. Identificación de restricciones.
        8. Presentación de resultados.
        """
    )


# =========================================================
# CARGA DE DATOS
# =========================================================

elif opcion == "Carga de datos":

    st.title("Carga de información")

    st.markdown(
        """
        En esta sección se cargan los archivos DXF utilizados
        por el prototipo para realizar el análisis geométrico
        y operacional.
        """
    )

    st.divider()

    col1, col2 = st.columns(2)

    # -----------------------------------------------------
    # LEVANTAMIENTO
    # -----------------------------------------------------

    with col1:

        st.subheader("Levantamiento")

        archivo_nube = st.file_uploader(
            "Seleccione el archivo DXF del levantamiento",
            type=["dxf"],
            key="nube"
        )

        if archivo_nube is not None:

            try:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".dxf"
                ) as archivo_temporal:

                    archivo_temporal.write(
                        archivo_nube.getbuffer()
                    )

                    ruta = archivo_temporal.name

                puntos = leer_nube_puntos_dxf(ruta)

                contornos = leer_contornos_por_seccion_dxf(
                    ruta
                )

                os.remove(ruta)

                st.session_state["puntos"] = puntos

                st.session_state["contornos"] = contornos

                st.session_state["nombre_nube"] = (
                    archivo_nube.name
                )

                st.success(
                    "Levantamiento cargado correctamente."
                )

                col_a, col_b = st.columns(2)

                with col_a:

                    st.metric(
                        "Puntos procesados",
                        f"{len(puntos):,}"
                    )

                with col_b:

                    st.metric(
                        "Contornos detectados",
                        len(contornos)
                    )

            except Exception as e:

                st.error(
                    f"Error al leer el levantamiento: {e}"
                )

    # -----------------------------------------------------
    # SECCIONES DE DISEÑO
    # -----------------------------------------------------

    with col2:

        st.subheader("Secciones de diseño")

        archivo_secciones = st.file_uploader(
            "Seleccione el archivo DXF de diseño",
            type=["dxf"],
            key="archivo_secciones"
        )

        if archivo_secciones is not None:

            try:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".dxf"
                ) as archivo_temporal:

                    archivo_temporal.write(
                        archivo_secciones.getbuffer()
                    )

                    ruta = archivo_temporal.name

                secciones = leer_secciones_dxf(ruta)

                os.remove(ruta)

                st.session_state["secciones"] = secciones

                st.session_state["nombre_secciones"] = (
                    archivo_secciones.name
                )

                st.success(
                    "Secciones cargadas correctamente."
                )

                st.metric(
                    "Secciones procesadas",
                    len(secciones)
                )

            except Exception as e:

                st.error(
                    f"Error al leer las secciones: {e}"
                )

    # -----------------------------------------------------
    # GRADIENTE
    # -----------------------------------------------------

    st.divider()

    st.subheader("Gradiente / eje del túnel")

    st.markdown(
        """
        El gradiente corresponde al eje longitudinal del túnel
        y constituye información de referencia para la orientación
        del análisis.
        """
    )

    archivo_gradiente = st.file_uploader(
        "Seleccione el archivo DXF del gradiente",
        type=["dxf"],
        key="archivo_gradiente"
    )

    if archivo_gradiente is not None:

        try:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".dxf"
            ) as archivo_temporal:

                archivo_temporal.write(
                    archivo_gradiente.getbuffer()
                )

                ruta = archivo_temporal.name

            gradiente = leer_gradiente_dxf(ruta)

            os.remove(ruta)

            st.session_state["gradiente"] = gradiente

            st.session_state["nombre_gradiente"] = (
                archivo_gradiente.name
            )

            st.success(
                "Gradiente cargado correctamente."
            )

            st.metric(
                "Puntos del gradiente",
                len(gradiente)
            )

        except Exception as e:

            st.error(
                f"Error al leer el gradiente: {e}"
            )

    # -----------------------------------------------------
    # ESTADO
    # -----------------------------------------------------

    st.divider()

    st.subheader("Estado de la información")

    col1, col2, col3 = st.columns(3)

    with col1:

        if "puntos" in st.session_state:

            st.success("✓ Levantamiento cargado")

            st.caption(
                st.session_state["nombre_nube"]
            )

        else:

            st.warning("Levantamiento pendiente")

    with col2:

        if "secciones" in st.session_state:

            st.success("✓ Secciones cargadas")

            st.caption(
                st.session_state["nombre_secciones"]
            )

        else:

            st.warning("Secciones pendientes")

    with col3:

        if "gradiente" in st.session_state:

            st.success("✓ Gradiente cargado")

            st.caption(
                st.session_state["nombre_gradiente"]
            )

        else:

            st.warning("Gradiente pendiente")


# =========================================================
# VISUALIZACIÓN
# =========================================================

elif opcion == "Visualización":

    st.title("Visualización tridimensional")

    # -----------------------------------------------------
    # NUBE
    # -----------------------------------------------------

    if "puntos" not in st.session_state:

        st.warning(
            "Primero debe cargar un levantamiento."
        )

    else:

        puntos = st.session_state["puntos"]

        st.subheader("Levantamiento")

        figura = visualizar_nube(puntos)

        st.plotly_chart(
            figura,
            use_container_width=True
        )

    st.divider()

    # -----------------------------------------------------
    # SECCIONES DE DISEÑO
    # -----------------------------------------------------

    if "secciones" not in st.session_state:

        st.warning(
            "Primero debe cargar las secciones."
        )

    else:

        secciones = st.session_state["secciones"]

        st.subheader(
            "Perfiles de diseño del túnel"
        )

        st.info(
            "Las secciones se muestran en su posición "
            "tridimensional original como perfiles cerrados."
        )

        figura = visualizar_secciones_diseno(
            secciones
        )

        st.plotly_chart(
            figura,
            use_container_width=True
        )

    st.divider()

    # -----------------------------------------------------
    # GRADIENTE
    # -----------------------------------------------------

    if "gradiente" not in st.session_state:

        st.warning(
            "Primero debe cargar el gradiente."
        )

    else:

        gradiente = st.session_state["gradiente"]

        st.subheader("Gradiente del túnel")

        st.write(
            f"Puntos del eje: {len(gradiente)}"
        )

        st.dataframe(
            gradiente,
            use_container_width=True
        )
        
    # -----------------------------------------------------
    # VISTA INTEGRADA
    # -----------------------------------------------------

    st.divider()

    st.subheader(
        "Vista integrada del túnel"
    )

    st.markdown(
        """
        Esta visualización integra en una misma vista
        tridimensional el levantamiento, las secciones
        de diseño y el gradiente del túnel.
        """
    )

    if (
        "puntos" not in st.session_state
        or "secciones" not in st.session_state
        or "gradiente" not in st.session_state
    ):

        st.warning(
            "Para generar la vista integrada debe "
            "cargar el levantamiento, las secciones "
            "de diseño y el gradiente."
        )

    else:

        puntos = st.session_state["puntos"]
        secciones = st.session_state["secciones"]
        gradiente = st.session_state["gradiente"]

        try:

            figura_integrada = visualizar_integrado(
                puntos,
                secciones,
                gradiente,                
            )

            st.plotly_chart(
                figura_integrada,
                use_container_width=True
            )

        except Exception as e:

            st.error(
                f"No fue posible generar la visualización integrada: {e}"
            )


# =========================================================
# ANÁLISIS GEOMÉTRICO
# =========================================================

elif opcion == "Análisis geométrico":

    st.title("Análisis geométrico")

    requisitos = [
        "puntos",
        "secciones",
        "gradiente",
        "contornos"
    ]

    faltantes = [
        elemento
        for elemento in requisitos
        if elemento not in st.session_state
    ]

    if faltantes:

        st.warning(
            "Faltan datos necesarios para ejecutar "
            "el análisis geométrico."
        )

        st.write(
            "Datos pendientes:",
            ", ".join(faltantes)
        )

    else:

        st.success(
            "Información necesaria cargada correctamente."
        )

        st.subheader("Parámetros de análisis")

        tolerancia = st.number_input(
            "Espesor de selección de sección (m)",
            min_value=0.01,
            max_value=1.0,
            value=0.10,
            step=0.01
        )

        st.write(
            f"Espesor utilizado: ± {tolerancia:.2f} m"
        )

        st.divider()

        if st.button(
            "Ejecutar análisis geométrico",
            type="primary"
        ):

            try:

                secciones = st.session_state["secciones"]

                contornos = st.session_state["contornos"]

                st.info(
                    "Comparando geometría de diseño "
                    "con el levantamiento..."
                )

                resultado_comparacion = comparar_secciones(
                    secciones,
                    contornos
                )

                st.session_state[
                    "resultado_comparacion"
                ] = resultado_comparacion

                # -------------------------------------------------
                # EVALUACIÓN DE DESVIACIONES
                # -------------------------------------------------

                resultados = resultado_comparacion[
                    "resultados"
                ]

                evaluaciones = evaluar_desviaciones(
                    resultados
                )

                st.session_state[
                    "evaluaciones_desviaciones"
                ] = evaluaciones

                st.success(
                    "Análisis geométrico ejecutado correctamente."
                )

            except Exception as e:

                st.error(
                    f"Error durante el análisis: {e}"
                )

        # ---------------------------------------------------------
        # MOSTRAR RESULTADOS
        # ---------------------------------------------------------

        if "resultado_comparacion" in st.session_state:

            resultado = st.session_state[
                "resultado_comparacion"
            ]

            resumen = resultado["resumen"]

            st.divider()

            st.subheader(
                "Resumen del análisis geométrico"
            )

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "Secciones analizadas",
                    resumen[
                        "secciones_analizadas"
                    ]
                )

            with col2:

                st.metric(
                    "Área diseño promedio",
                    f"{resumen['area_diseno_promedio']:.3f} m²"
                )

            with col3:

                st.metric(
                    "Área real promedio",
                    f"{resumen['area_real_promedio']:.3f} m²"
                )

            with col4:

                st.metric(
                    "Distancia promedio",
                    f"{resumen['distancia_promedio']:.3f} m"
                )

            st.divider()

            st.subheader(
                "Comparación por sección"
            )

            filas_comparacion = []

            for r in resultado["resultados"]:

                filas_comparacion.append({

                    "Sección":
                        r["seccion"],

                    "Área diseño (m²)":
                        r["diseno"]["area"],

                    "Área real (m²)":
                        r["levantamiento"]["area"],

                    "Diferencia área (m²)":
                        r["diferencias"]["area"],

                    "Área real / diseño (%)":
                        r["diferencias"][
                            "porcentaje_area"
                        ],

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

                    "Distancia promedio (m)":
                        r["distancias"]["promedio"]
                })

            st.dataframe(
                pd.DataFrame(filas_comparacion),
                use_container_width=True
            )

        # ---------------------------------------------------------
        # DESVIACIONES
        # ---------------------------------------------------------

        if "evaluaciones_desviaciones" in st.session_state:

            st.divider()

            st.subheader(
                "Evaluación de desviaciones"
            )

            evaluaciones = st.session_state[
                "evaluaciones_desviaciones"
            ]

            try:

                # -------------------------------------------------
                # CORRECCIÓN
                # -------------------------------------------------

                lista_evaluaciones = (
                    obtener_lista_evaluaciones(
                        evaluaciones
                    )
                )

                filas = evaluaciones_a_filas(
                    lista_evaluaciones
                )

                st.dataframe(
                    pd.DataFrame(filas),
                    use_container_width=True
                )

            except Exception as e:

                st.error(
                    "No fue posible convertir las evaluaciones "
                    f"a tabla: {e}"
                )

    # ============================================================
    # VISUALIZACIÓN OPERACIONAL POR SECCIÓN
    # ============================================================

    st.divider()

    st.subheader(
        "Visualización operacional por sección"
    )

    st.markdown(
        """
        La siguiente vista permite revisar gráficamente la
        relación entre el diseño, el levantamiento real y las
        dimensiones del equipo seleccionado considerando la
        holgura mínima definida.
        """
    )

    # ============================================================
    # VALIDAR RESULTADOS NECESARIOS
    # ============================================================

    if (
        "resultado_comparacion" not in st.session_state
        or "resultado_operacional" not in st.session_state
    ):

        st.info(
            "Para visualizar una sección debe ejecutar primero "
            "el análisis geométrico y posteriormente la "
            "evaluación operacional."
        )

    else:

        # ========================================================
        # RECUPERAR RESULTADOS
        # ========================================================

        resultado_comparacion = (
            st.session_state["resultado_comparacion"]
        )

        resultado_operacional = (
            st.session_state["resultado_operacional"]
        )

        secciones_diseno = (
            st.session_state["secciones"]
        )

        contornos_reales = (
            st.session_state["contornos"]
        )

        resultados_geometricos = (
            resultado_comparacion.get(
                "resultados",
                []
            )
        )

        evaluaciones_operacionales = (
            resultado_operacional.get(
                "evaluaciones",
                []
            )
        )

        # ========================================================
        # VALIDAR QUE EXISTAN RESULTADOS
        # ========================================================

        if (
            not resultados_geometricos
            or not evaluaciones_operacionales
        ):

            st.warning(
                "No existen resultados suficientes para generar "
                "la visualización operacional."
            )

        else:

            # ====================================================
            # SECCIONES DISPONIBLES
            # ====================================================

            secciones_disponibles = [
                evaluacion["seccion"]
                for evaluacion
                in evaluaciones_operacionales
            ]

            seccion_seleccionada = st.selectbox(
                "Seleccione una sección",
                options=secciones_disponibles,
                key="selector_seccion_operacional"
            )

            # ====================================================
            # BUSCAR RESULTADO GEOMÉTRICO
            # ====================================================

            resultado_seccion = next(
                (
                    resultado
                    for resultado
                    in resultados_geometricos
                    if resultado.get("seccion")
                    == seccion_seleccionada
                ),
                None
            )

            # ====================================================
            # BUSCAR EVALUACIÓN OPERACIONAL
            # ====================================================

            evaluacion_seccion = next(
                (
                    evaluacion
                    for evaluacion
                    in evaluaciones_operacionales
                    if evaluacion.get("seccion")
                    == seccion_seleccionada
                ),
                None
            )
            
            # ====================================================
            # GEOMETRÍA ORIGINAL DE DISEÑO
            # ====================================================

            seccion_diseno_original = next(
                (
                    seccion
                    for seccion
                    in secciones_diseno
                    if seccion.get("id")
                    == seccion_seleccionada
                ),
                None
            )
            
            # ====================================================
            # CONTORNO REAL ORIGINAL
            # ====================================================

            contorno_real_original = next(
                (
                    contorno
                    for contorno
                    in contornos_reales
                    if (
                        contorno.get(
                            "id",
                            contorno.get(
                                "seccion"
                            )
                        )
                        == seccion_seleccionada
                    )
                ),
                None
            )
            
            if (
                contorno_real_original is None
                and isinstance(
                    seccion_seleccionada,
                    int
                )
            ):

                indice = (
                    seccion_seleccionada - 1
                )

                if (
                    0 <= indice
                    < len(contornos_reales)
                ):

                    contorno_real_original = (
                        contornos_reales[indice]
                    )

            # ====================================================
            # VALIDACIÓN
            # ====================================================

            if (
                resultado_seccion is None
                or evaluacion_seccion is None
                or seccion_diseno_original is None
                or contorno_real_original is None
            ):

                st.warning(
                    "No fue posible relacionar los resultados "
                    "geométricos y operacionales de la sección "
                    "seleccionada."
                )

            else:

                # ================================================
                # DATOS OPERACIONALES
                # ================================================

                margen_ancho = float(
                    evaluacion_seccion[
                        "margenes"
                    ]["ancho"]
                )

                margen_altura = float(
                    evaluacion_seccion[
                        "margenes"
                    ]["altura"]
                )

                estado = (
                    evaluacion_seccion["estado"]
                )

                restriccion = (
                    evaluacion_seccion["restriccion"]
                )

                # ================================================
                # INDICADORES
                # ================================================

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Estado",
                    estado
                )

                col2.metric(
                    "Margen de ancho",
                    f"{margen_ancho:.3f} m"
                )

                col3.metric(
                    "Margen de altura",
                    f"{margen_altura:.3f} m"
                )

                st.caption(
                    f"Resultado: {restriccion}"
                )

                # ================================================
                # DIMENSIONES DE EVALUACIÓN
                # ================================================

                ancho_disponible = float(
                    evaluacion_seccion[
                        "disponible"
                    ]["ancho"]
                )

                ancho_requerido = float(
                    evaluacion_seccion[
                        "requerido"
                    ]["ancho"]
                )

                altura_disponible = float(
                    evaluacion_seccion[
                        "disponible"
                    ]["altura"]
                )

                altura_requerida = float(
                    evaluacion_seccion[
                        "requerido"
                    ]["altura"]
                )

                st.markdown(
                    "#### Dimensiones de evaluación"
                )

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Ancho disponible",
                    f"{ancho_disponible:.3f} m"
                )

                c2.metric(
                    "Ancho requerido",
                    f"{ancho_requerido:.3f} m"
                )

                c3.metric(
                    "Altura disponible",
                    f"{altura_disponible:.3f} m"
                )

                c4.metric(
                    "Altura requerida",
                    f"{altura_requerida:.3f} m"
                )

                # ================================================
                # VISUALIZACIÓN
                # ================================================

                try:

                    figura_operacional = (
                        visualizar_seccion_operacional(
                            seccion_diseno_original,
                            contorno_real_original,
                            resultado_seccion,
                            evaluacion_seccion
                        )
                    )

                    st.plotly_chart(
                        figura_operacional,
                        use_container_width=True
                    )

                except Exception as e:

                    st.error(
                        "No fue posible generar la "
                        "visualización operacional: "
                        f"{e}"
                    )



# ============================================================
# EVALUACIÓN OPERACIONAL
# ============================================================

elif opcion == "Evaluación operacional":

    st.title("Evaluación operacional")

    st.markdown(
        """
        Esta etapa permite evaluar la factibilidad geométrica
        de tránsito de un equipo a través de las secciones
        levantadas del túnel.
        """
    )

    # --------------------------------------------------------
    # VALIDAR ANÁLISIS GEOMÉTRICO
    # --------------------------------------------------------

    if "resultado_comparacion" not in st.session_state:

        st.warning(
            "Primero debe ejecutar el análisis geométrico."
        )

    else:

        # ====================================================
        # PARÁMETROS DEL EQUIPO
        # ====================================================

        st.subheader(
            "Parámetros del equipo"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            ancho_equipo = st.number_input(
                "Ancho del equipo (m)",
                min_value=0.10,
                value=3.00,
                step=0.10
            )

        with col2:

            alto_equipo = st.number_input(
                "Altura del equipo (m)",
                min_value=0.10,
                value=3.00,
                step=0.10
            )

        with col3:

            holgura = st.number_input(
                "Holgura mínima (m)",
                min_value=0.00,
                value=0.50,
                step=0.05
            )

        # ----------------------------------------------------
        # EXPLICACIÓN
        # ----------------------------------------------------

        ancho_requerido = (
            ancho_equipo
            + 2 * holgura
        )

        altura_requerida = (
            alto_equipo
            + holgura
        )

        st.info(
            f"Para estos parámetros se requiere un ancho "
            f"mínimo de {ancho_requerido:.2f} m y una "
            f"altura mínima de {altura_requerida:.2f} m."
        )

        # ====================================================
        # EJECUTAR
        # ====================================================

        if st.button(
            "Evaluar factibilidad operacional",
            type="primary"
        ):

            try:

                resultado_comparacion = (
                    st.session_state[
                        "resultado_comparacion"
                    ]
                )

                resultados = (
                    resultado_comparacion[
                        "resultados"
                    ]
                )

                resultado_operacional = evaluar_operacion(
                    resultados,
                    ancho_equipo,
                    alto_equipo,
                    holgura
                )

                st.session_state[
                    "resultado_operacional"
                ] = resultado_operacional

            except Exception as e:

                st.error(
                    "No fue posible realizar la evaluación "
                    f"operacional: {e}"
                )

        # ====================================================
        # MOSTRAR RESULTADOS
        # ====================================================

        if (
            "resultado_operacional"
            in st.session_state
        ):

            resultado_operacional = (
                st.session_state[
                    "resultado_operacional"
                ]
            )

            resumen = (
                resultado_operacional[
                    "resumen"
                ]
            )

            st.divider()

            st.subheader(
                "Resumen operacional"
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Secciones evaluadas",
                resumen[
                    "secciones_evaluadas"
                ]
            )

            col2.metric(
                "Tránsito factible",
                resumen[
                    "secciones_factibles"
                ]
            )

            col3.metric(
                "Con restricción",
                resumen[
                    "secciones_restringidas"
                ]
            )

            col4.metric(
                "Factibilidad",
                (
                    f"{resumen['porcentaje_factible']:.1f}%"
                )
            )

            # =================================================
            # TABLA
            # =================================================

            st.subheader(
                "Evaluación por sección"
            )

            evaluaciones = (
                resultado_operacional[
                    "evaluaciones"
                ]
            )

            filas = (
                evaluaciones_operacionales_a_filas(
                    evaluaciones
                )
            )

            df_operacional = pd.DataFrame(
                filas
            )

            # Redondear columnas numéricas
            columnas_numericas = [
                "Ancho disponible (m)",
                "Ancho requerido (m)",
                "Margen ancho (m)",
                "Altura disponible (m)",
                "Altura requerida (m)",
                "Margen altura (m)"
            ]

            for columna in columnas_numericas:

                if columna in df_operacional.columns:

                    df_operacional[columna] = (
                        df_operacional[columna]
                        .round(3)
                    )

            st.dataframe(
                df_operacional,
                use_container_width=True,
                hide_index=True
            )
            






# ============================================================
# RESULTADOS Y REPORTES
# ============================================================

elif opcion == "Resultados y reportes":

    st.title(
        "Resultados y reportes"
    )

    st.markdown(
        """
        Esta sección integra los resultados del análisis
        geométrico y de la evaluación operacional,
        permitiendo revisar los principales indicadores
        obtenidos por el prototipo.
        """
    )


    # ========================================================
    # VALIDAR RESULTADOS
    # ========================================================

    if (
        "resultado_comparacion"
        not in st.session_state
    ):

        st.warning(
            "Debe ejecutar primero el análisis geométrico."
        )

    else:

        resultado_comparacion = (
            st.session_state[
                "resultado_comparacion"
            ]
        )


        resultados_geometricos = (
            resultado_comparacion.get(
                "resultados",
                []
            )
        )


        # ====================================================
        # EVALUACIÓN OPERACIONAL
        # ====================================================

        if (
            "resultado_operacional"
            in st.session_state
        ):

            resultado_operacional = (
                st.session_state[
                    "resultado_operacional"
                ]
            )

            evaluaciones_operacionales = (
                resultado_operacional.get(
                    "evaluaciones",
                    []
                )
            )

        else:

            evaluaciones_operacionales = []


        # ====================================================
        # RESUMEN FINAL
        # ====================================================

        resumen_final = generar_resumen_final(
            resultados_geometricos,
            evaluaciones_operacionales
        )


        st.subheader(
            "Resumen general"
        )


        col1, col2, col3 = st.columns(3)


        col1.metric(
            "Secciones analizadas",
            resumen_final[
                "secciones_analizadas"
            ]
        )


        col2.metric(
            "Área real promedio",
            (
                f"{resumen_final['area_real_promedio']:.3f} m²"
            )
        )


        col3.metric(
            "Distancia promedio",
            (
                f"{resumen_final['distancia_promedio']:.3f} m"
            )
        )


        # ====================================================
        # RESUMEN OPERACIONAL
        # ====================================================

        if evaluaciones_operacionales:

            col1, col2, col3 = st.columns(3)


            col1.metric(
                "Secciones factibles",
                resumen_final[
                    "secciones_factibles"
                ]
            )


            col2.metric(
                "Con restricción potencial",
                resumen_final[
                    "secciones_restringidas"
                ]
            )


            col3.metric(
                "Factibilidad operacional",
                (
                    f"{resumen_final['factibilidad_porcentaje']:.1f}%"
                )
            )


        else:

            st.info(
                "La evaluación operacional aún no ha sido ejecutada."
            )


        # ====================================================
        # TABLA INTEGRADA
        # ====================================================

        st.divider()

        st.subheader(
            "Resultados integrados por sección"
        )


        filas_integradas = integrar_resultados(
            resultados_geometricos,
            evaluaciones_operacionales
        )


        df_integrado = pd.DataFrame(
            filas_integradas
        )


        columnas_numericas = [

            "Área diseño (m²)",
            "Ancho diseño (m)",
            "Altura diseño (m)",

            "Área real (m²)",
            "Ancho real (m)",
            "Altura real (m)",

            "Diferencia área (m²)",
            "Área real respecto diseño (%)",

            "Diferencia ancho (m)",
            "Diferencia altura (m)",

            "Distancia promedio contornos (m)",

            "Ancho requerido (m)",
            "Altura requerida (m)",

            "Margen ancho (m)",
            "Margen altura (m)"
        ]


        for columna in columnas_numericas:

            if columna in df_integrado.columns:

                df_integrado[columna] = (
                    pd.to_numeric(
                        df_integrado[columna],
                        errors="coerce"
                    ).round(3)
                )


        st.dataframe(
            df_integrado,
            use_container_width=True,
            hide_index=True
        )


        # ====================================================
        # SECCIONES CON RESTRICCIÓN
        # ====================================================

        if evaluaciones_operacionales:

            restringidas = [

                evaluacion

                for evaluacion
                in evaluaciones_operacionales

                if evaluacion["estado"]
                != "Tránsito factible"
            ]


            st.divider()

            st.subheader(
                "Sectores con restricción potencial"
            )


            if restringidas:

                for evaluacion in restringidas:

                    seccion = (
                        evaluacion["seccion"]
                    )

                    restriccion = (
                        evaluacion[
                            "restriccion"
                        ]
                    )

                    margen_ancho = (
                        evaluacion[
                            "margenes"
                        ]["ancho"]
                    )

                    margen_altura = (
                        evaluacion[
                            "margenes"
                        ]["altura"]
                    )


                    st.warning(
                        f"Sección {seccion}: "
                        f"{restriccion}. "
                        f"Margen de ancho: "
                        f"{margen_ancho:.3f} m; "
                        f"margen de altura: "
                        f"{margen_altura:.3f} m."
                    )

            else:

                st.success(
                    "No se identificaron restricciones "
                    "geométricas potenciales para el equipo "
                    "evaluado."
                )


        # ====================================================
        # EXPORTACIÓN
        # ====================================================

        st.divider()

        st.subheader(
            "Exportar resultados"
        )


        csv = df_integrado.to_csv(
            index=False
        ).encode(
            "utf-8-sig"
        )


        st.download_button(
            label="Descargar resultados en CSV",
            data=csv,
            file_name=(
                "resultados_validacion_tuneles.csv"
            ),
            mime="text/csv"
        )