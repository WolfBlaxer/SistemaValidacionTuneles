import ezdxf
import numpy as np
from ezdxf.math import OCS

def leer_contornos_por_seccion_dxf(ruta):

    doc = ezdxf.readfile(ruta)
    msp = doc.modelspace()

    secciones = []
    contador = 1

    for pl in msp.query('LWPOLYLINE[layer=="SECCIONES"]'):

        ocs = OCS(pl.dxf.extrusion)
        elevation = pl.dxf.elevation

        vertices = []

        for x, y, *_ in pl.get_points("xyseb"):
            Xw, Yw, Zw = ocs.to_wcs((x, y, elevation))
            vertices.append((Xw, Yw, Zw))

        secciones.append({
            "id": contador,
            "vertices": vertices,
            "cerrada": pl.closed
        })

        contador += 1

    if not secciones:
        raise ValueError("No se encontraron secciones reales en la layer SECCIONES.")

    return secciones
