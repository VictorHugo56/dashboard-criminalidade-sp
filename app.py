import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
st.set_page_config(
    page_title="Monitor de Criminalidade SP (2024)", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Estilo CSS ---
st.markdown("""
<style>
    .metric-card { background-color: #262730; border-radius: 10px; padding: 15px; }
</style>
""", unsafe_allow_html=True)

st.title("🕵️ Monitor Inteligente de Criminalidade - São Paulo (2024)")
st.markdown("---")

# --- 1. Carregamento ---
@st.cache_data
def carregar_dados():
    caminho_arquivo = 'data/roubos_veiculos.xlsx'
    try:
        colunas = [
            'LATITUDE', 'LONGITUDE', 'DATA_OCORRENCIA_BO', 'HORA_OCORRENCIA', 
            'LOGRADOURO', 'BAIRRO', 'DESCR_MARCA_VEICULO', 'DESCR_TIPO_VEICULO'
        ]
        df = pd.read_excel(caminho_arquivo, engine='openpyxl', usecols=colunas)
        return df
    except Exception as e:
        try:
            df = pd.read_excel(caminho_arquivo, engine='openpyxl')
            return df
        except:
            st.error(f"Erro crítico: {e}")
            return None

# --- Função Auxiliar: Agrupar Veículos ---
def categorizar_veiculo(tipo):
    tipo = str(tipo).upper()
    if tipo in ['AUTOMOVEL', 'AUTOMÓVEL', 'CAMINHONETE', 'CAMIONETA', 'UTILITÁRIO', 'UTILITARIO']:
        return 'Carros e Leves'
    elif tipo in ['MOTOCICLO', 'MOTONETA', 'CICLOMOTOR', 'TRICICLO']:
        return 'Motos'
    elif tipo in ['CAMINHÃO', 'CAMINHAO', 'CAMINHÃO TRATOR', 'ONIBUS', 'ÔNIBUS', 'MICRO-ONIBUS', 'TRATOR RODAS']:
        return 'Pesados (Caminhões/Ônibus)'
    else:
        return 'Outros/Reboques'

# --- 2. Limpeza ---
def limpar_dados(df):
    mapa_colunas = {
        'DATA_OCORRENCIA_BO': 'Data', 'HORA_OCORRENCIA': 'Hora',
        'LATITUDE': 'lat', 'LONGITUDE': 'lon', 'LOGRADOURO': 'Rua',
        'BAIRRO': 'Bairro', 'DESCR_MARCA_VEICULO': 'Modelo', 'DESCR_TIPO_VEICULO': 'Tipo'
    }
    df.rename(columns=mapa_colunas, inplace=True)

    # Limpeza Geo
    df = df.dropna(subset=['lat', 'lon'])
    df['lat'] = pd.to_numeric(df['lat'], errors='coerce')
    df['lon'] = pd.to_numeric(df['lon'], errors='coerce')
    df = df[(df['lat'] != 0) & (df['lon'] != 0)]

    # Limpeza Data
    df['Data'] = pd.to_datetime(df['Data'], errors='coerce')
    df = df.dropna(subset=['Data'])
    
    # FILTRO DE ANO: Garantir apenas 2024
    df = df[df['Data'].dt.year == 2024]

    # Feature Engineering
    df['Dia_Semana'] = df['Data'].dt.day_name()
    mapa_dias = {'Monday': 'Segunda', 'Tuesday': 'Terça', 'Wednesday': 'Quarta', 
                 'Thursday': 'Quinta', 'Friday': 'Sexta', 'Saturday': 'Sábado', 'Sunday': 'Domingo'}
    df['Dia_Semana'] = df['Dia_Semana'].map(mapa_dias)
    
    # Mês (Nome Abreviado)
    df['Mes_Nome'] = df['Data'].dt.strftime('%b') # Jan, Feb...
    df['Mes_Num'] = df['Data'].dt.month
    
    # Categorização de Veículos
    df['Categoria_Veiculo'] = df['Tipo'].apply(categorizar_veiculo)

    # Preenchimento de Nulos para texto
    colunas_texto = ['Bairro', 'Rua', 'Modelo', 'Hora']
    for col in colunas_texto:
        if col in df.columns:
            df[col] = df[col].astype(str).replace('nan', 'Não Informado')

    return df

# --- Execução ---
df_bruto = carregar_dados()

if df_bruto is not None:
    df = limpar_dados(df_bruto)

    # --- Sidebar ---
    st.sidebar.header("🎯 Filtros")
    
    # Filtro de Mês
    lista_meses = sorted(df['Mes_Num'].unique())
    meses_sel = st.sidebar.multiselect("Selecionar Meses", lista_meses, format_func=lambda x: pd.to_datetime(f"2024-{x}-01").strftime('%B'))
    
    # Filtro Categoria Veículo
    cats_veiculo = sorted(df['Categoria_Veiculo'].unique())
    cat_sel = st.sidebar.multiselect("Categoria do Veículo", cats_veiculo, default=cats_veiculo)
    
    # Filtro Bairro
    bairros = sorted(df['Bairro'].unique())
    bairro_sel = st.sidebar.multiselect("Bairro", bairros)

    # Aplicar Filtros
    if meses_sel:
        df = df[df['Mes_Num'].isin(meses_sel)]
    if cat_sel:
        df = df[df['Categoria_Veiculo'].isin(cat_sel)]
    if bairro_sel:
        df = df[df['Bairro'].isin(bairro_sel)]

    # --- KPIs ---
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Roubos (2024)", f"{len(df):,}".replace(",", "."))
    
    if not df.empty:
        df_validos_bairro = df[df['Bairro'] != 'Não Informado']
        if not df_validos_bairro.empty:
            col2.metric("Bairro Crítico", df_validos_bairro['Bairro'].value_counts().idxmax())
        
        col3.metric("Categoria Principal", df['Categoria_Veiculo'].value_counts().idxmax())
        
        df_validos_hora = df[df['Hora'] != 'Não Informado']
        if not df_validos_hora.empty:
            col4.metric("Hora Crítica", df_validos_hora['Hora'].value_counts().idxmax())

    st.markdown("---")

    # --- Abas ---
    tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Mapa", "📅 Tempo", "🚗 Veículos", "📍 Locais"])

    with tab1:
        st.subheader("Concentração Geoespacial")
        # --- AJUSTE AQUI: Amostragem para 50k ---
        if len(df) > 50000:
            st.info("Visualizando amostra de 50k pontos para otimizar performance.")
            df_map = df.sample(50000)
        else:
            df_map = df
        
        if not df_map.empty:
            fig = px.density_mapbox(df_map, lat='lat', lon='lon', radius=10,
                                    center=dict(lat=-23.55, lon=-46.63), zoom=9,
                                    mapbox_style="carto-darkmatter")
            fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0}, height=600)
            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 📈 Evolução Mensal (2024)")
            df_mes = df.groupby(['Mes_Num', 'Mes_Nome']).size().reset_index(name='Total')
            df_mes = df_mes.sort_values('Mes_Num')
            
            fig_line = px.line(df_mes, x='Mes_Nome', y='Total', markers=True, 
                               color_discrete_sequence=['#00CC96'])
            st.plotly_chart(fig_line, use_container_width=True)
            
        with c2:
            st.markdown("#### 📆 Dias da Semana")
            order_days = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
            df_days = df['Dia_Semana'].value_counts().reindex(order_days).reset_index()
            df_days.columns = ['Dia', 'Total']
            
            fig_bar = px.bar(df_days, x='Dia', y='Total', color='Total', color_continuous_scale='Reds')
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("#### 🕐 Horários de Pico (Excluindo Nulos)")
        df_hora_clean = df[df['Hora'] != 'Não Informado']
        df_hora_agg = df_hora_clean['Hora'].value_counts().head(24).sort_index().reset_index()
        df_hora_agg.columns = ['Hora', 'Total']
        
        fig_h = px.bar(df_hora_agg, x='Hora', y='Total')
        st.plotly_chart(fig_h, use_container_width=True)

    with tab3:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 🚙 Categoria do Veículo")
            df_cat = df['Categoria_Veiculo'].value_counts().reset_index()
            df_cat.columns = ['Categoria', 'Total']
            fig_pie = px.pie(df_cat, names='Categoria', values='Total', hole=0.5, 
                             color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with c2:
            st.markdown("#### 🏎️ Top 10 Modelos (Excluindo Nulos)")
            df_mod = df[df['Modelo'] != 'Não Informado']
            df_mod = df_mod['Modelo'].value_counts().head(10).reset_index()
            df_mod.columns = ['Modelo', 'Total']
            
            fig_mod = px.bar(df_mod, x='Total', y='Modelo', orientation='h', 
                             color='Total', color_continuous_scale='Viridis')
            fig_mod.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_mod, use_container_width=True)

    with tab4:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 🏘️ Bairros Críticos")
            df_ba = df[df['Bairro'] != 'Não Informado']
            df_ba = df_ba['Bairro'].value_counts().head(15).reset_index()
            df_ba.columns = ['Bairro', 'Total']
            
            fig_ba = px.bar(df_ba, x='Total', y='Bairro', orientation='h')
            fig_ba.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_ba, use_container_width=True)
            
        with c2:
            st.markdown("#### 🛣️ Ruas Mais Perigosas")
            df_ru = df[df['Rua'] != 'Não Informado']
            df_ru = df_ru['Rua'].value_counts().head(15).reset_index()
            df_ru.columns = ['Rua', 'Total']
            
            fig_ru = px.bar(df_ru, x='Total', y='Rua', orientation='h', color_discrete_sequence=['#FF5733'])
            fig_ru.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_ru, use_container_width=True)