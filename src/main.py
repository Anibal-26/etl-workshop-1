import pandas as pd
from sqlalchemy import create_engine

print("1. Extrayendo datos...")
# Modificado: Se agregó ../ para buscar la carpeta data desde src
df = pd.read_csv('../data/raw/candidates.csv', sep=';')

print("2. Transformando datos y aplicando regla de negocio...")
# Regla: HIRED si Code Challenge >= 7 Y Technical Interview >= 7
df['is_hired'] = ((df['Code Challenge Score'] >= 7) & (df['Technical Interview Score'] >= 7)).astype(int)

# Crear Dimensiones
dim_candidate = df[['First Name', 'Last Name', 'Email']].drop_duplicates().reset_index(drop=True)
dim_candidate['candidate_id'] = dim_candidate.index + 1

dim_technology = pd.DataFrame(df['Technology'].unique(), columns=['technology_name']).reset_index(drop=True)
dim_technology['technology_id'] = dim_technology.index + 1

dim_country = pd.DataFrame(df['Country'].unique(), columns=['country_name']).reset_index(drop=True)
dim_country['country_id'] = dim_country.index + 1

dim_seniority = pd.DataFrame(df['Seniority'].unique(), columns=['seniority_name']).reset_index(drop=True)
dim_seniority['seniority_id'] = dim_seniority.index + 1

df['Application Date'] = pd.to_datetime(df['Application Date'])
dim_date = pd.DataFrame(df['Application Date'].unique(), columns=['application_date']).reset_index(drop=True)
dim_date['date_id'] = dim_date.index + 1
dim_date['year'] = dim_date['application_date'].dt.year

# Crear Tabla de Hechos (Fact Table)
fact_applications = df.merge(dim_candidate, on=['First Name', 'Last Name', 'Email']) \
                      .merge(dim_technology, left_on='Technology', right_on='technology_name') \
                      .merge(dim_country, left_on='Country', right_on='country_name') \
                      .merge(dim_seniority, left_on='Seniority', right_on='seniority_name') \
                      .merge(dim_date, left_on='Application Date', right_on='application_date')

# Seleccionar solo las columnas numéricas/IDs para la tabla de hechos
fact_applications = fact_applications[[
    'candidate_id', 'technology_id', 'country_id', 'seniority_id', 'date_id',
    'YOE', 'Code Challenge Score', 'Technical Interview Score', 'is_hired'
]]

print("3. Cargando datos a la base de datos PostgreSQL en Aiven (esto puede tardar unos minutos)...")
# Tu link de conexión
DB_URI = "postgresql://avnadmin:TU_PASSWORD_AQUI@worshop-anibalgranada06-02bc.a.aivencloud.com:19792/defaultdb?sslmode=require"
engine = create_engine(DB_URI)

# Subir tablas a la nube
dim_candidate.to_sql('dim_candidate', engine, if_exists='replace', index=False)
dim_technology.to_sql('dim_technology', engine, if_exists='replace', index=False)
dim_country.to_sql('dim_country', engine, if_exists='replace', index=False)
dim_seniority.to_sql('dim_seniority', engine, if_exists='replace', index=False)
dim_date.to_sql('dim_date', engine, if_exists='replace', index=False)
fact_applications.to_sql('fact_applications', engine, if_exists='replace', index=False)

print("¡ÉXITO! Todo el proceso ETL ha terminado. Los datos están en tu base de datos.")