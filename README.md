# 🕵️ Monitor Inteligente de Criminalidade - São Paulo (2024)

![Badge Concluído](http://img.shields.io/static/v1?label=STATUS&message=CONCLUIDO&color=GREEN&style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3.13-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.32-FF4B4B)

## 💼 Visão Geral do Projeto

Este projeto é um dashboard de **Business Intelligence (BI)** desenvolvido para monitorar e analisar padrões de roubo de veículos na cidade de São Paulo durante o ano de 2024. 

Diferente de visualizações estáticas, esta aplicação oferece uma experiência interativa que permite a gestores de segurança, seguradoras ou cidadãos responderem perguntas estratégicas como: *"Quais os modelos de veículos mais visados em cada bairro?"*, *"Qual o horário de pico da criminalidade na minha região?"* e *"Onde estão os verdadeiros hotspots criminais?"*.

### 🎯 Demonstração
![Map](newplot.png)
![Veiculos](image.png)

## 📊 Funcionalidades e Estrutura de Análise

O dashboard foi estruturado em 4 dimensões estratégicas de análise:

1.  **🗺️ Visão Geográfica (GeoAnalytics):**
    * Mapa de calor (Heatmap) interativo para identificar zonas de alta densidade criminal.
    * **Otimização de Big Data:** Algoritmo de amostragem inteligente que processa visualizações de +50.000 pontos sem perda de performance no navegador.

2.  **📅 Análise Temporal:**
    * Monitoramento da tendência mensal (evolução Jan-Dez 2024).
    * Identificação de padrões semanais (ex: dias úteis vs. finais de semana).
    * Análise granular de horários de pico (excluindo dados nulos para maior precisão).

3.  **🚗 Perfil dos Veículos:**
    * **Feature Engineering:** Algoritmo de classificação que agrupa dezenas de tipos de veículos em categorias táticas (Carros, Motos, Pesados).
    * Ranking dos Top 10 modelos mais visados (ex: "Qual a moto mais roubada?").

4.  **📍 Locais Críticos:**
    * Ranking dinâmico dos bairros com maior índice de criminalidade.
    * Identificação de "Hotspots" por logradouro (Ruas e Avenidas mais perigosas).

## 🛠️ Stack Tecnológica

* **Linguagem:** Python 3.13
* **Frontend/Framework:** Streamlit (para criação da Web App interativa).
* **Visualização de Dados:** Plotly Express (Gráficos interativos e Mapbox).
* **Engenharia de Dados:**
    * **Pandas:** Limpeza, tratamento de *nulls* (`NaN`), conversão de tipos e *feature engineering* (extração de dia da semana, categorização de strings).
    * **OpenPyXL:** Leitura otimizada de arquivos governamentais (.xlsx).

## 🔧 Como Executar Localmente

1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/SEU-USUARIO/dashboard-criminalidade-sp.git](https://github.com/SEU-USUARIO/dashboard-criminalidade-sp.git)
    cd dashboard-criminalidade-sp
    ```

2.  **Crie um ambiente virtual (Recomendado):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # No Windows: venv\Scripts\activate
    ```

3.  **Instale as dependências:**
    ```bash
    pip install streamlit pandas plotly openpyxl
    ```

4.  **Execute a aplicação:**
    ```bash
    streamlit run app.py
    ```

## 📂 Fonte de Dados
Os dados utilizados são públicos e foram obtidos através do portal da [Transparência da Secretaria de Segurança Pública de São Paulo (SSP-SP)](http://www.ssp.sp.gov.br/transparencia/). O dataset atual contempla ocorrências filtradas do ano de **2024**.

## 🤔 Limitações e Próximos Passos
Demonstrando transparência e pensamento crítico sobre o projeto:
* **Dados Nulos:** A base original possui inconsistências de preenchimento (ex: campos de hora ou bairro vazios). O dashboard aplica filtros automáticos para remover esses ruídos das visualizações, garantindo a integridade da análise.
* **Próximo Passo:** Implementar um pipeline de atualização automática (ETL) que busque os dados novos da SSP todo dia 25 do mês.

---
**Autor:** [Victor Hugo Almeida] - [[Meu LinkedIn](https://www.linkedin.com/in/victor-h-almeida/)]