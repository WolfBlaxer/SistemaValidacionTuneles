Fecha: 03-09-2026

# Sistema Inteligente para el Análisis Geométrico y Operacional de Túneles Mineros

Prototipo computacional desarrollado como proyecto académico de Ingeniería en Computación e Informática de la Universidad Andrés Bello (UNAB).

El sistema tiene como propósito apoyar la validación geométrica de excavaciones subterráneas y realizar una evaluación simplificada de las condiciones de tránsito de equipos mineros, comparando información de diseño con información obtenida a partir de levantamientos.

## Descripción

En minería subterránea, la geometría construida de una excavación puede presentar diferencias respecto de su diseño original. Estas variaciones pueden afectar las condiciones disponibles para el tránsito de equipos y requieren ser identificadas oportunamente antes de la operación.

El prototipo automatiza parte de este proceso mediante la lectura y procesamiento de información geométrica en formato DXF, permitiendo comparar secciones de diseño con secciones provenientes del levantamiento, identificar desviaciones y evaluar condiciones geométricas básicas para el tránsito de equipos.

En el caso de estudio utilizado para el desarrollo del MVP, la información del levantamiento tiene su origen en una nube de puntos obtenida mediante dron. Esta nube es preprocesada externamente para generar las secciones utilizadas por la aplicación.

Por lo tanto, la versión actual del MVP no procesa directamente archivos crudos de nubes de puntos, sino información geométrica derivada de ellas y estructurada en formato DXF.

## Funcionalidades principales

El prototipo permite:

- Cargar información geométrica desde archivos DXF.
- Leer secciones de diseño y levantamiento.
- Leer información correspondiente al gradiente de la excavación.
- Visualizar información geométrica en un entorno tridimensional.
- Obtener y procesar secciones de la excavación.
- Comparar secciones de diseño y levantamiento.
- Calcular parámetros geométricos como:
  - área;
  - perímetro;
  - ancho;
  - altura;
  - diferencias entre diseño y levantamiento.
- Identificar desviaciones geométricas.
- Evaluar condiciones simplificadas de tránsito para un equipo minero.
- Considerar dimensiones de ancho y altura del equipo.
- Incorporar una holgura mínima definida para la evaluación.
- Identificar potenciales restricciones geométricas.
- Presentar resultados mediante tablas y visualizaciones.
- Generar resultados para apoyar el análisis del caso de estudio.

## Flujo general

El flujo utilizado por el prototipo puede resumirse de la siguiente manera:

```text
Levantamiento mediante dron
          ↓
    Nube de puntos 3D
          ↓
 Preprocesamiento externo
          ↓
Secciones de levantamiento
          ↓
       Archivos DXF
          ↓
     Prototipo Python
          ↓
  Análisis geométrico
          ↓
Evaluación operacional
          ↓
       Resultados
```

La información de diseño y gradiente también es incorporada mediante archivos DXF.

## Arquitectura

La aplicación utiliza una arquitectura modular organizada lógicamente en:

```text
Capa de presentación
        ↓
Capa de procesamiento
        ↓
Módulos de acceso y estructuración de datos
        ↓
Archivos DXF locales
```

La interfaz de usuario es implementada mediante Streamlit y los diferentes módulos de Python separan las responsabilidades asociadas a lectura de datos, procesamiento geométrico, evaluación operacional, visualización y generación de resultados.

## Tecnologías utilizadas

El proyecto fue desarrollado principalmente utilizando:

- Python
- Streamlit
- ezdxf
- NumPy
- Pandas
- Plotly

## Estructura general del proyecto

```text
SistemaValidacionTuneles/
│
├── app.py
├── README.md
├── requirements.txt
├── pytest.ini
├── .gitignore
│
├── data/
│   ├── diseno/
│   │   ├── diseno.dxf
│   │   └── gradiente.dxf
│   │
│   └── levantamiento/
│       └── levantamiento.dxf
│
├── modules/
│   ├── __init__.py
│   ├── _dxf_reader_secciones.py
│   ├── dxf_reader_puntos.py
│   ├── dxf_reader_gradiente.py
│   ├── dxf_reader_contornos_por_seccion.py
│   ├── comparador_secciones.py
│   ├── evaluador_desviaciones.py
│   ├── evaluador_operacional.py
│   ├── generador_reportes.py
│   └── visualization.py
│
├── tests/
│   └── ...
│
└── outputs/
```

> La estructura puede variar ligeramente dependiendo de la versión final del prototipo.

## Instalación

### 1. Clonar el repositorio

```bash
git clone <URL-DEL-REPOSITORIO>
```

Ingresar a la carpeta del proyecto:

```bash
cd SistemaValidacionTuneles
```

### 2. Crear un entorno virtual

En Windows:

```bash
python -m venv .venv
```

Activar el entorno:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Instalar las dependencias

```bash
pip install -r requirements.txt
```

## Ejecución

Con el entorno virtual activado, ejecutar:

```bash
streamlit run app.py
```

Streamlit iniciará la aplicación local y permitirá acceder a la interfaz desde el navegador web.

## Datos de entrada

El prototipo utiliza información en formato DXF correspondiente a:

- diseño de la excavación;
- secciones provenientes del levantamiento;
- gradiente.

Para el caso de estudio, las secciones del levantamiento fueron obtenidas a partir del preprocesamiento externo de una nube de puntos capturada mediante dron.

## Análisis geométrico

El sistema compara las secciones correspondientes al diseño y al levantamiento.

Entre los parámetros analizados se encuentran:

- área;
- perímetro;
- ancho;
- altura;
- diferencias geométricas;
- distancia entre contornos.

Estos resultados permiten identificar sectores donde la geometría levantada presenta diferencias respecto de la geometría considerada en el diseño.

## Evaluación operacional

La evaluación operacional implementada corresponde a una aproximación geométrica simplificada.

Para cada sección se consideran:

- ancho disponible;
- altura disponible;
- ancho del equipo;
- altura del equipo;
- holgura mínima requerida.

El ancho requerido se determina mediante:

```text
ancho requerido = ancho del equipo + 2 × holgura
```

Mientras que la altura requerida corresponde a:

```text
altura requerida = altura del equipo + holgura
```

A partir de estas condiciones, el sistema clasifica las secciones mediante estados como:

- **Tránsito factible**
- **Restricción potencial**

Esta evaluación constituye una herramienta de apoyo al análisis y no reemplaza una evaluación operacional, geomecánica o de seguridad realizada por profesionales responsables.

## Caso de estudio

Para la validación funcional del MVP se utilizó un caso de estudio compuesto por secciones de diseño y levantamiento de una excavación subterránea.

El análisis permitió comparar sistemáticamente ambas geometrías e identificar diferencias en parámetros como área, ancho y altura.

Posteriormente, las dimensiones disponibles fueron utilizadas para realizar una evaluación simplificada de las condiciones geométricas necesarias para el tránsito de un equipo.

## Alcances y limitaciones

El proyecto corresponde a un **MVP académico** y presenta las siguientes consideraciones:

- La ejecución se realiza localmente.
- La versión actual procesa información geométrica estructurada en DXF.
- La nube de puntos es preprocesada externamente antes de ingresar al sistema.
- No se realiza procesamiento directo de archivos crudos de nube de puntos.
- La evaluación operacional utiliza una aproximación geométrica basada principalmente en ancho, altura y holgura.
- No se realiza una simulación cinemática completa del movimiento del equipo.
- No se simulan trayectorias ni radios de giro de forma explícita.
- Los resultados corresponden a una herramienta de apoyo al análisis y no constituyen una autorización operacional.

## Trabajo futuro

Como posibles extensiones del proyecto se consideran:

- incorporación directa de archivos de nube de puntos;
- automatización del proceso de generación de secciones;
- análisis de mayores volúmenes de información;
- incorporación de geometrías más detalladas de equipos;
- análisis de trayectorias y radios de giro;
- incorporación de nuevas reglas de evaluación operacional;
- integración con otras plataformas utilizadas en procesos de diseño y validación minera.

## Autor

**Ariel Araya S.M.**  
Proyecto académico  
Ingeniería en Computación e Informática  
Universidad Andrés Bello (UNAB)

## Uso académico

Este repositorio corresponde a un prototipo desarrollado con fines académicos. Los resultados generados por la aplicación deben interpretarse considerando los alcances y limitaciones definidos para el MVP.