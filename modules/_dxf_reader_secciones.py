
import ezdxf
import numpy as np
from ezdxf.math import OCS


def leer_secciones_dxf(ruta_archivo):
    """
    Lee las secciones de diseño desde la layer SECTION.

    Las coordenadas del DXF se transforman a coordenadas
    reales 3D mediante OCS.

    Retorna una lista:

    {
        "id": int,
        "vertices": [(X, Y, Z), ...],
        "cerrada": True
    }

    Donde:

        X = Este
        Y = Norte
        Z = Cota
    """

    doc = ezdxf.readfile(ruta_archivo)
    msp = doc.modelspace()

    secciones = []
    contador = 1

    # ========================================================
    # LWPOLYLINE DE DISEÑO
    # ========================================================

    for pl in msp.query('LWPOLYLINE[layer=="SECTION"]'):

        # Sistema de coordenadas local de la polilínea
        ocs = OCS(pl.dxf.extrusion)

        # Elevación definida en el DXF
        elevation = pl.dxf.elevation

        vertices = []

        # ----------------------------------------------------
        # Leer vértices
        # ----------------------------------------------------

        for x, y, *_ in pl.get_points("xyseb"):

            # Coordenadas locales → coordenadas reales 3D
            Xw, Yw, Zw = ocs.to_wcs(
                (x, y, elevation)
            )

            vertices.append(
                (
                    float(Xw),
                    float(Yw),
                    float(Zw)
                )
            )

        # ----------------------------------------------------
        # Cerrar contorno
        # ----------------------------------------------------

        if vertices:

            if vertices[0] != vertices[-1]:

                vertices.append(vertices[0])

            secciones.append(
                {
                    "id": contador,
                    "vertices": vertices,
                    "cerrada": True
                }
            )

            contador += 1

    # ========================================================
    # VALIDACIÓN
    # ========================================================

    if not secciones:

        raise ValueError(
            "No se encontraron secciones de diseño "
            "en la layer SECTION."
        )

    return secciones

