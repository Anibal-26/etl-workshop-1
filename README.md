# Workshop 1: ETL Pipeline & Data Warehouse 

##  Objetivo del Proyecto
El objetivo de este proyecto es diseñar e implementar un pipeline ETL (Extracción, Transformación, Carga) completo, simulando un reto real de Ingeniería de Datos. El sistema procesa 50,000 registros crudos de aplicaciones de candidatos, aplica reglas de negocio y carga los datos estructurados en un Data Warehouse en PostgreSQL utilizando un Modelo Dimensional (Esquema en Estrella). Finalmente, genera KPIs analíticos directamente desde el Data Warehouse.

##  Tecnologías Utilizadas
* **Lenguaje:** Python
* **Procesamiento de Datos:** Pandas
* **Base de Datos:** PostgreSQL (Despliegue en la nube vía Aiven)
* **ORM/Conexión:** SQLAlchemy, psycopg2
* **Visualización de Datos:** Plotly

##  Diseño del Esquema en Estrella y Grano
* **Grano:** Una fila por aplicación de candidato.
* **Decisiones de Diseño:** Se eligió un Esquema en Estrella (Star Schema) para optimizar las consultas analíticas. Se generaron claves subrogadas (IDs enteros) para todas las tablas de dimensiones (`dim_candidate`, `dim_technology`, `dim_country`, `dim_seniority`, `dim_date`) para independizar el Data Warehouse de las claves naturales del sistema de origen. La tabla central `fact_applications` contiene las claves foráneas hacia las dimensiones y la métrica calculada `is_hired` (contratado).

![Esquema en Estrella](diagramas/capturas/Modelo_de_estrella.png)

##  Lógica ETL y Supuestos de Calidad de Datos
1. **Extracción:** Los datos crudos se extraen de `candidates.csv` utilizando Pandas.
2. **Transformación:** * **Regla de Negocio:** Un candidato se marca como contratado (`is_hired = 1`) SOLO SI su `Code Challenge Score >= 7` Y su `Technical Interview Score >= 7`.
   * Se extrajeron los registros únicos para las dimensiones y se les asignaron claves subrogadas.
   * **Supuestos:** Se asumió que los valores nulos eran insignificantes para este conjunto de datos en particular. Los duplicados se manejaron respetando estrictamente el nivel de grano (por aplicación).
3. **Carga:** Los DataFrames transformados se cargaron en una base de datos PostgreSQL en la nube utilizando SQLAlchemy.

##  Cómo Ejecutar el Proyecto
1. Instalar las dependencias:
   
   pip install -r requirements.txt


2. Ejecutar el pipeline ETL (desde la carpeta principal):
   
   python src/main.py

3. Generar Visualizaciones:

   python src/visualizaciones.py

##  Resultados de Ejemplo (KPIs)
*Los reportes se generan consultando directamente el Data Warehouse, no el CSV crudo.*

### 1. Contrataciones por Tecnología
![Contrataciones por Tecnología](diagramas/capturas/Grafica_1.png)

### 2. Contrataciones por Año
![Contrataciones por Año](diagramas/capturas/Grafica_2.png)

### 3. Contrataciones por Seniority
![Contrataciones por Seniority](diagramas/capturas/Grafica_3.png)

### 4. Contrataciones por País (Foco LATAM/USA)
![Contrataciones por País](diagramas/capturas/Grafica_4.png)

### 5. Tasa General de Contratación (%)
![Tasa General de Contratación](diagramas/capturas/Grafica_5.png)

### 6. Promedio de Puntajes (Solo Contratados)
![Promedio de Puntajes](diagramas/capturas/Grafica_6.png)