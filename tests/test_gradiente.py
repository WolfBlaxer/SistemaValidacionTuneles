from modules.dxf_reader_gradiente import leer_gradiente_dxf


ruta = "D:\\CURSO\\UNAB\\2026\\SistemaValidacionTuneles\\data\\diseno\\gradiente.dxf"


gradiente = leer_gradiente_dxf(ruta)

print("=" * 50)
print("GRADIENTE")
print("=" * 50)

print("Cantidad de puntos:", len(gradiente))
print("Dimensiones:", gradiente.shape)

print("\nPrimeros puntos:")

for punto in gradiente[:5]:
    print(punto)