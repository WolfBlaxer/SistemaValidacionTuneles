from modules.dxf_reader_puntos import leer_nube_puntos_dxf
from modules._dxf_reader_secciones import leer_secciones_dxf


# ---------------------------------------------------------
# ARCHIVOS DE PRUEBA
# ---------------------------------------------------------

archivo_puntos = "data/levantamiento/levantamiento.dxf"
archivo_secciones = "data/diseno/diseno.dxf"


# ---------------------------------------------------------
# PRUEBA NUBE DE PUNTOS
# ---------------------------------------------------------

try:

    puntos = leer_nube_puntos_dxf(archivo_puntos)

    print("====================================")
    print("NUBE DE PUNTOS")
    print("====================================")

    print(f"Cantidad de puntos: {len(puntos)}")
    print(f"Dimensiones: {puntos.shape}")

    print("Primeros 5 puntos:")

    print(puntos[:5])

except Exception as e:

    print("Error leyendo nube de puntos:")
    print(e)


# ---------------------------------------------------------
# PRUEBA SECCIONES
# ---------------------------------------------------------

try:

    secciones = leer_secciones_dxf(archivo_secciones)

    print("\n====================================")
    print("SECCIONES")
    print("====================================")

    print(f"Cantidad de secciones: {len(secciones)}")

    for seccion in secciones:

        print(
            f"Sección {seccion['id']}: "
            f"{len(seccion['vertices'])} vértices | "
            f"Cerrada: {seccion['cerrada']}"
        )

except Exception as e:

    print("Error leyendo secciones:")
    print(e)