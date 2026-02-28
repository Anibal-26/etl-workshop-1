import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
import os

print("Conectando a la base de datos...")
DB_URI = "postgresql://avnadmin:TU_PASSWORD_AQUI@worshop-anibalgranada06-02bc.a.aivencloud.com:19792/defaultdb?sslmode=require"
engine = create_engine(DB_URI)

# Modificado: Se agregó ../ para guardar los diagramas en la carpeta principal
# Crear carpeta diagramas si no existe
if not os.path.exists('../diagramas'):
    os.makedirs('../diagramas')

# 1. Hires by Technology
print("Generando Gráfico 1...")
df_tech = pd.read_sql("""
SELECT t.technology_name, SUM(f.is_hired) as total_hires
FROM fact_applications f JOIN dim_technology t ON f.technology_id = t.technology_id
GROUP BY t.technology_name ORDER BY total_hires DESC
""", engine)
fig1 = px.bar(df_tech, x='technology_name', y='total_hires', title='1. Contrataciones por Tecnología')
fig1.write_html("../diagramas/grafico_1.html")

# 2. Hires by Year
print("Generando Gráfico 2...")
df_year = pd.read_sql("""
SELECT d.year, SUM(f.is_hired) as total_hires
FROM fact_applications f JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year ORDER BY d.year
""", engine)
fig2 = px.line(df_year, x='year', y='total_hires', title='2. Contrataciones por Año', markers=True)
fig2.update_xaxes(dtick=1)
fig2.write_html("../diagramas/grafico_2.html")

# 3. Hires by Seniority
print("Generando Gráfico 3...")
df_seniority = pd.read_sql("""
SELECT s.seniority_name, SUM(f.is_hired) as total_hires
FROM fact_applications f JOIN dim_seniority s ON f.seniority_id = s.seniority_id
GROUP BY s.seniority_name
""", engine)
fig3 = px.pie(df_seniority, values='total_hires', names='seniority_name', title='3. Contrataciones por Seniority')
fig3.write_html("../diagramas/grafico_3.html")

# 4. Hires by Country over Years
print("Generando Gráfico 4...")
df_country = pd.read_sql("""
SELECT d.year, c.country_name, SUM(f.is_hired) as total_hires
FROM fact_applications f 
JOIN dim_country c ON f.country_id = c.country_id
JOIN dim_date d ON f.date_id = d.date_id
WHERE c.country_name IN ('United States', 'Brazil', 'Colombia', 'Ecuador')
GROUP BY d.year, c.country_name ORDER BY d.year
""", engine)
if not df_country.empty:
    fig4 = px.line(df_country, x='year', y='total_hires', color='country_name', title='4. Contrataciones por País (Foco LATAM/USA)', markers=True)
    fig4.update_xaxes(dtick=1)
    fig4.write_html("../diagramas/grafico_4.html")

# 5. KPI Extra 1: Tasa de Contratación
print("Generando Gráfico 5...")
df_rate = pd.read_sql("""
SELECT 
    COUNT(*) as total_applications,
    SUM(is_hired) as total_hires,
    ROUND((SUM(is_hired) * 100.0) / COUNT(*), 2) as hire_rate_percentage
FROM fact_applications
""", engine)
fig5 = go.Figure(go.Indicator(
    mode = "number+gauge",
    value = float(df_rate['hire_rate_percentage'][0]),
    title = {'text': "5. Tasa General de Contratación (%)"},
    gauge = {'axis': {'range': [None, 100]}}
))
fig5.write_html("../diagramas/grafico_5.html")

# 6. KPI Extra 2: Promedio de Puntajes
print("Generando Gráfico 6...")
df_avg_scores = pd.read_sql("""
SELECT 
    ROUND(AVG("Code Challenge Score"), 2) as avg_code_score,
    ROUND(AVG("Technical Interview Score"), 2) as avg_interview_score
FROM fact_applications
WHERE is_hired = 1
""", engine)
fig6 = go.Figure(data=[
    go.Bar(name='Code Challenge', x=['Promedio Contratados'], y=[df_avg_scores['avg_code_score'][0]]),
    go.Bar(name='Technical Interview', x=['Promedio Contratados'], y=[df_avg_scores['avg_interview_score'][0]])
])
fig6.update_layout(title='6. Promedio de Puntajes (Solo Contratados)', barmode='group')
fig6.write_html("../diagramas/grafico_6.html")

print("¡Listo! Ve a la carpeta 'diagramas' (fuera de src) y abre los archivos .html para verlos.")