import ezdxf
import numpy as np
from ezdxf.math import OCS

def leer_gradiente_dxf(ruta_archivo):
    """
    Lee una POLYLINE 3D desde la layer GRADIENTE.
    Retorna un array Nx3 con [X, Y, Z].
    """

    doc = ezdxf.readfile(ruta_archivo)
    msp = doc.modelspace()

    puntos = []
    
    # ========================================================
    # LWPOLYLINE
    # ========================================================
    for pl in msp.query('LWPOLYLINE[layer=="GRADIENTE"]'):

        ocs = OCS(pl.dxf.extrusion)

        elevation = pl.dxf.elevation

        for x, y, *_ in pl.get_points("xyseb"):

            Xw, Yw, Zw = ocs.to_wcs(
                (x, y, elevation)
            )

            puntos.append(
                [Xw, Yw, Zw]
            )
            
    # ========================================================
    # POLYLINE
    # ========================================================
    # Buscar POLYLINE (3D) en la layer GRADIENTE
    for pl in msp.query('POLYLINE[layer=="GRADIENTE"]'):

        # Recorrer los vértices
        for v in pl.vertices:
            puntos.append([
                float(v.dxf.location.x),
                float(v.dxf.location.y),
                float(v.dxf.location.z)
            ])

    if not puntos:
        #raise ValueError("No se encontró una POLYLINE en la layer GRADIENTE.")
        raise ValueError(
            "No se encontraron elementos "
            "en la layer GRADIENTE."
        )
    return np.array(puntos, dtype=float)
