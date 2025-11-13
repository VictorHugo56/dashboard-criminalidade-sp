import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página
st.set_page_config(page_title="Monitor de Criminalidade SP", layout="wide")

# Título e Subtítulo
st.title("🕵️ Monitor Inteligente de Criminalidade - São Paulo")
st.markdown("---")

# 1. Carregamento
@st.cache_data
def carregar_dados():
    caminho_arquivo = 'data/roubos_veiculos.xlsx' 
    try:
        colunas = ['LATITUDE', 'LONGITUDE', 'DATA_OCORRENCIA_BO', 'HORA_OCORRENCIA', 'LOGRADOURO', 'BAIRRO']
        df = pd.read_excel(caminho_arquivo, engine='openpyxl', usecols=colunas)
        return df
    except Exception as e:
        st.error(f"Erro de leitura: {e}")
        return None

# 2. Limpeza
def limpar_dados(df):
    # Remove linhas sem localização
    df = df.dropna(subset=['LATITUDE', 'LONGITUDE'])
    
    # Converte coordenadas para números
    df['LATITUDE'] = pd.to_numeric(df['LATITUDE'], errors='coerce')
    df['LONGITUDE'] = pd.to_numeric(df['LONGITUDE'], errors='coerce')
    
    # Filtra coordenadas inválidas (0,0 ou vazias)
    df = df[(df['LATITUDE'] != 0) & (df['LONGITUDE'] != 0)]
    df = df.dropna(subset=['LATITUDE', 'LONGITUDE'])
    
    # Renomeia para o padrão do Plotly/Streamlit
    df.rename(columns={'LATITUDE': 'lat', 'LONGITUDE': 'lon'}, inplace=True)
    
    # Converte Datas
    df['DATA_OCORRENCIA_BO'] = pd.to_datetime(df['DATA_OCORRENCIA_BO'])
    
    # Força as colunas de texto a serem lidas como STRING
    df['BAIRRO'] = df['BAIRRO'].astype(str)
    df['LOGRADOURO'] = df['LOGRADOURO'].astype(str)
    df['HORA_OCORRENCIA'] = df['HORA_OCORRENCIA'].astype(str)

    # --- O PULO DO GATO (LIMPEZA EXTRA) ---
    # Removemos linhas onde o Bairro ou a Hora são 'nan' (texto) ou vazios
    df = df[df['BAIRRO'] != 'nan']
    df = df[df['HORA_OCORRENCIA'] != 'nan']
    
    return df

# --- Execução Principal ---

df_bruto = carregar_dados()

if df_bruto is not None:
    df_limpo = limpar_dados(df_bruto)
    
    # --- Sidebar (Filtros) ---
    st.sidebar.header("Filtros")
    
    # Filtro de Data
    min_date = df_limpo['DATA_OCORRENCIA_BO'].min().date()
    max_date = df_limpo['DATA_OCORRENCIA_BO'].max().date()
    
    data_selecionada = st.sidebar.date_input(
        "Selecione o Período",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )
    
    # Filtro de Bairro (Multiselect)
    # Agora que forçamos para string, o sorted vai funcionar!
    todos_bairros = sorted(df_limpo['BAIRRO'].unique())
    bairros_selecionados = st.sidebar.multiselect("Filtrar por Bairro", todos_bairros)

    # Aplicando Filtros
    mask_data = (df_limpo['DATA_OCORRENCIA_BO'].dt.date >= data_selecionada[0]) & \
                (df_limpo['DATA_OCORRENCIA_BO'].dt.date <= data_selecionada[1])
    df_filtrado = df_limpo.loc[mask_data]

    if bairros_selecionados:
        df_filtrado = df_filtrado[df_filtrado['BAIRRO'].isin(bairros_selecionados)]

    # --- KPIs ---
    col1, col2, col3 = st.columns(3)
    total_crimes = len(df_filtrado)
    col1.metric("Total de Ocorrências", f"{total_crimes:,}".replace(",", "."))
    
    # Média diária
    dias = (data_selecionada[1] - data_selecionada[0]).days + 1
    if dias > 0:
        col2.metric("Média Diária de Roubos", f"{total_crimes / dias:.1f}")

    # Bairro mais perigoso do filtro atual
    if not df_filtrado.empty:
        # value_counts retorna uma Série, pegamos o índice do primeiro (o nome do bairro)
        bairro_top = df_filtrado['BAIRRO'].value_counts().idxmax()
        col3.metric("Bairro com + Ocorrências", bairro_top)

    st.markdown("---")

    # --- MAPA OTIMIZADO ---
    st.subheader(f"🗺️ Mapa de Calor (Densidade)")

    try:
        # OTIMIZAÇÃO: Amostragem para performance se tiver muitos dados
        if len(df_filtrado) > 20000:
            st.info(f"Exibindo amostra de 20.000 pontos para otimizar performance (Total real: {total_crimes})")
            df_mapa = df_filtrado.sample(20000)
        else:
            df_mapa = df_filtrado

        # Se o filtro zerar os dados, não tenta plotar
        if not df_mapa.empty:
            fig_map = px.density_mapbox(
                df_mapa, 
                lat='lat', 
                lon='lon',
                radius=15,
                center=dict(lat=-23.55, lon=-46.63), 
                zoom=9,
                mapbox_style="carto-darkmatter",
                color_continuous_scale="portland"
            )
            fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0}, height=500)
            st.plotly_chart(fig_map, use_container_width=True)
        else:
            st.warning("Nenhum dado encontrado para os filtros selecionados.")
        
    except Exception as e:
        st.error(f"Erro no mapa: {e}")

    # --- GRÁFICOS DE ANÁLISE (Bairros e Horários) ---
    st.markdown("---")
    col_g1, col_g2 = st.columns(2)

    # Se não tiver dados, não mostra gráficos vazios
    if not df_filtrado.empty:
        with col_g1:
            st.subheader("🕐 Picos de Horário")
            if 'HORA_OCORRENCIA' in df_filtrado.columns:
                # Limpa e converte hora (garante que é string para agrupar)
                df_filtrado['HORA_OCORRENCIA'] = df_filtrado['HORA_OCORRENCIA'].astype(str)
                # Contagem por hora e pega os top 15 horários para não poluir
                df_hora = df_filtrado['HORA_OCORRENCIA'].value_counts().head(15).sort_index().reset_index()
                df_hora.columns = ['Hora', 'Ocorrências']
                
                # Ordena por hora se possível, senão por contagem
                fig_hora = px.bar(df_hora, x='Hora', y='Ocorrências', 
                                color='Ocorrências', color_continuous_scale='Reds')
                st.plotly_chart(fig_hora, use_container_width=True)

        with col_g2:
            st.subheader("🏘️ Top 10 Bairros Mais Perigosos")
            # Top 10 Bairros
            df_bairro = df_filtrado['BAIRRO'].value_counts().head(10).reset_index()
            df_bairro.columns = ['Bairro', 'Ocorrências']
            
            fig_bairro = px.bar(df_bairro, x='Ocorrências', y='Bairro', orientation='h',
                                color='Ocorrências', color_continuous_scale='Reds')
            fig_bairro.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_bairro, use_container_width=True)
    else:
        st.info("Ajuste os filtros para ver os gráficos.")