import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from sqlalchemy import create_engine

#Configuracion
# Definir scope de permisos para leer y escribir en sheets.

SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

# nombre del google sheet
SHEET_NAME = 'Calistenia'

def extract_data():
    '''
    Conectamos Google Sheets y descargamos datos de la 1er hoja
    Retornamos un DataFrame de pandas.
    '''
    print("Conectando a Google Sheets...")
    try:
        #autenticar usuario con json
        creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
        client = gspread.authorize(creds)
        
        #abrir google sheet
        spreadsheet = client.open(SHEET_NAME)
        
        #seleccionar la primera hoja
        sheet = spreadsheet.sheet1
        
        #Extraer registros
        data = sheet.get_all_records()
        
        #Convertir a Dataframe de pandas
        df = pd.DataFrame(data)
        
        print(f"Datos descargados {len(df)} registros.")
        return df
    except Exception as e:
        print("Error al conectar o extraer datos de Google Sheets:", e)
        return None
    
def transform_data(df):
    """
    Recibimos el DataFrame en crudo y aplicamos:
    1. Casting de tipos
    2. Sanitizacion de los datos
    3. Feature Engineering (si aplica)
    Retornamos el Dataframe listo para Staging o Produccion
    """
    print("Iniciando etapa de Transformacion de datos...")
    
    # Nos interesa trabajar en la copia para no modificar los datos en memoria
    df_clean = df.copy()
    
    #1. Casting de tipos
    # utilizamos 'dayfirst=True' para formatos de fecha dd/mm/yyyy 
    # y 'errors=coerce' para manejar NaT las fechas invalidas
    df_clean['Fecha'] = pd.to_datetime(df_clean['Fecha'], dayfirst=True, errors='coerce')
    
    #2. Sanitizacion de datos (Handling Dirty Data)
    # Definimos la funcion de limpieza para la columna 'Carga'
    # Es correcto asumir logica defensiva (aprueba de dummies)
    def limpiar_carga(valor):
        #si es numerico, retornamos float
        if isinstance(valor, (int, float)):
            return float(valor)
        
        #si es string, limpiamos y convertimos a minusculas
        valor_str = str(valor).strip().lower()
        
        # En caso de que sea -, Libre o Anillas, significa 0 carga 
        if valor_str in ['-', 'libre', 'anillas',""]:
            return 0.0
        
        # En caso de que sea 10kg o 10 kg, extraemos el numero
        import re
        numeros = re.findall(r"[-+]?\d*\.\d+|\d+", valor_str) #regex para extraer enteros o floats
        if numeros:
            return float(numeros[0])
        
        return 0.0 #default
    
    # Aplicamos limpiar_carga a todas la columna
    df_clean["Peso_Extra_KG"] = df_clean["Carga"].apply(limpiar_carga)
    
    #3. Feature Engineering (si aplica)
    # Calculamos el volumen total como series * repeticiones 
    # A futuro podemos agregar peso extra si es necesario y el peso corporal
    df_clean["Volumen_Total"] = df_clean["Series"] * df_clean["Repeticiones"]
    
    #Eliminamos las filas que tengan fecha invalida (NaT)
    df_clean.dropna(subset=['Fecha'], inplace=True)
    
    print("Tranformacion de datos completada.")
    return df_clean
    
    
from sqlalchemy import create_engine
# --- CONFIGURACIÓN DE BASE DE DATOS ---
# ⚠️ IMPORTANTE: Pegá acá tu URL de Neon entre comillas.
# En un trabajo real, esto iría en una variable de entorno (.env) por ciberseguridad.
DATABASE_URL = "postgres//usuario:password@host:port/dbname"

def load_data(df, table_name="entrenamiento_calistenia"):
    """
    Recibe un DataFrame transformado y lo carga en PostgreSQL.
    Usa el modo 'append' para agregar nuevos registros.
    """
    print(f"Iniciando carga a Base de Datos ({table_name})...")
    
    try:
        # 1. Crear el motor de conexión (Engine)
        # El engine es el gestor de conexiones a la DB.
        engine = create_engine(DATABASE_URL)
        
        # 2. Escribir en SQL (Pandas + SQLAlchemy)
        # if_exists='append': Si la tabla ya existe, agrega datos. Si no, la crea.
        # index=False: No guardar el índice numérico de Pandas (0, 1, 2...).
        df.to_sql(table_name, con=engine, if_exists='append', index=False)
        
        print("Carga completada exitosamente en Neon DB.")
        return True
        
    except Exception as e:
        print(f"Error en la carga a DB: {e}")
        return False
    
    
    
    #Main
if __name__ == "__main__":
    df_entrenamiento = extract_data()
        
    if df_entrenamiento is not None:
        #2. Transformacion de datos
        df_entrenamiento = transform_data(df_entrenamiento)
        
        if not df_entrenamiento.empty:
            load_data(df_entrenamiento)
            
            print("\nPipeline completado")
            
        else: 
            print("No existen datos para cargar")
        
            
            