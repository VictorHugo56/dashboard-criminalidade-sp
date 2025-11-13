# 🕵️ Monitor Inteligente de Criminalidade - São Paulo

![Badge em Desenvolvimento](http://img.shields.io/static/v1?label=STATUS&message=CONCLUIDO&color=GREEN&style=for-the-badge)

## 📖 Visão Geral

Este projeto é um dashboard interativo de **Business Intelligence** focado na análise da segurança pública em São Paulo. Utilizando dados oficiais da Secretaria de Segurança Pública (SSP-SP), a aplicação permite monitorar manchas criminais (Heatmaps), identificar horários críticos e ranquear bairros com maior incidência de roubos de veículos.

O objetivo é transformar dados tabulares brutos em visualizações geoespaciais acionáveis para tomada de decisão.

## 🖼️ Demonstração

![newplot.png](newplot.png)

## 🛠️ Tecnologias Utilizadas

* **Python 3.13**: Linguagem base.
* **Streamlit**: Framework para construção da aplicação web interativa.
* **Plotly Express**: Biblioteca de visualização para gráficos dinâmicos e mapas de densidade.
* **Pandas**: Manipulação e limpeza de dados.
* **OpenPyXL**: Leitura de arquivos governamentais (.xlsx).

## 🚀 Funcionalidades Principais

* **🗺️ GeoAnalytics (Mapa de Calor):** Visualização interativa da densidade criminal utilizando latitude/longitude. Inclui otimização de performance via amostragem automática para grandes volumes de dados (>20k pontos).
* **🔍 Filtros Dinâmicos:** O usuário pode filtrar a análise por **Período (Data)** e **Bairro**, atualizando todos os indicadores em tempo real.
* **📊 KPIs de Negócio:** Cálculo automático de total de ocorrências, média diária e bairro mais crítico.
* **📉 Análise Temporal:** Gráfico de barras identificando os picos de horário das ocorrências.
* **🏆 Ranking:** Top 10 bairros com maior índice de criminalidade na seleção atual.

## 🔧 Desafios Técnicos Superados

1.  **Engenharia de Dados:** Tratamento de inconsistências nos dados da SSP (coordenadas vazias, mistura de tipos de dados nas colunas de texto/números).
2.  **Performance:** Implementação de cache (`@st.cache_data`) para carregamento rápido e lógica de amostragem para renderizar mapas pesados sem travar o navegador.
3.  **Visualização:** Uso de temas escuros (*Carto Darkmatter*) para melhor contraste e visualização profissional dos dados.

## 📂 Como Executar Localmente

1.  Clone o repositório:
    ```bash
    git clone [https://github.com/SEU-USUARIO/dashboard-criminalidade-sp.git](https://github.com/SEU-USUARIO/dashboard-criminalidade-sp.git)
    ```
2.  Instale as dependências:
    ```bash
    pip install streamlit pandas plotly openpyxl
    ```
3.  Execute a aplicação:
    ```bash
    streamlit run app.py
    ```
4.  O dashboard abrirá automaticamente no seu navegador.

## 📊 Fonte de Dados
Os dados utilizados são públicos e foram obtidos através do portal da [Transparência da SSP-SP](http://www.ssp.sp.gov.br/transparencia/).

---
Desenvolvido por [Victor Hugo Almeida]

