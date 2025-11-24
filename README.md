\# Calistenia Data Pipeline (ETL)



Un pipeline de Ingeniería de Datos automatizado para extraer, transformar y cargar métricas de entrenamiento deportivo.



\## Descripción

Este proyecto resuelve el problema de la dispersión de datos de entrenamiento (registrados manualmente) mediante la implementación de un proceso \*\*ETL (Extract, Transform, Load)\*\* robusto.

El sistema conecta fuentes de datos no estructuradas (Google Sheets) con una base de datos relacional en la nube, asegurando la integridad y persistencia histórica para futuros análisis.



\## Arquitectura

\* \*\*Fuente (Source):\*\* Google Sheets (API).

\* \*\*Procesamiento:\*\* Python + Pandas.

\* \*\*Destino (Target):\*\* PostgreSQL (Neon Cloud).

\* \*\*Orquestación:\*\* Ejecución local (Scalable to Airflow/Cron).



\## Tecnologías

\* \*\*Lenguaje:\*\* Python 3.10+

\* \*\*Librerías Clave:\*\*

&nbsp;   \* `pandas`: Manipulación y limpieza de datos (Vectorización).

&nbsp;   \* `gspread`: Conexión a Google APIs.

&nbsp;   \* `sqlalchemy`: ORM para carga eficiente a base de datos.

&nbsp;   \* `psycopg2`: Driver de PostgreSQL.



\##  Funcionalidades

1\.  \*\*Extracción Segura:\*\* Autenticación vía Service Account (GCP IAM).

2\.  \*\*Transformación \& Sanitización:\*\*

&nbsp;   \* Casting de tipos (`str` -> `datetime/float`).

&nbsp;   \* Limpieza de datos sucios (Regex para unidades de medida).

&nbsp;   \* Feature Engineering (Cálculo de Volumen de Reps).

3\.  \*\*Carga Idempotente:\*\* Ingesta de datos en PostgreSQL (Append strategy).



\##  Setup

1\. Clonar el repositorio.

2\. Instalar dependencias: `pip install -r requirements.txt`

3\. Configurar credenciales:

&nbsp;   \* Colocar `credentials.json` (GCP) en la raíz.

&nbsp;   \* Configurar URL de base de datos en `etl.py`.

4\. Ejecutar: `python etl.py`



---

\*Proyecto realizado como parte de mi formación en Ingeniería en Sistemas (UTN).\*

