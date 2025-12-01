# 📊 Dashboard de Processos — Streamlit (Modo com Planilha Fixa)

Este projeto implementa um **pipeline completo de leitura, tratamento e visualização** de uma planilha empresarial de processos, contendo três abas distintas:

- **Processos** → Mapa hierárquico (Categoria / Macro / Processo / Subprocesso)
- **Geral** → Tabela quantitativa com volumes por processo
- **Relacionados aos serviços** → Tabela quantitativa complementar

A aplicação é executada via **Streamlit**, permitindo visualizações interativas, filtros dinâmicos e exportação de dados tratados.

Este README é voltado para **desenvolvedores que assumirem o projeto**.

---

# 🏗️ Arquitetura Geral

O sistema consiste em dois módulos principais:

## **1. `dados.py` — Camada de Extração e Tratamento**

Responsável por:

- Ler a planilha Excel (3 abas distintas)
- Tratar células mescladas (via forward fill)
- Normalizar dados textuais
- Corrigir formatação numérica
- Gerar DataFrames padronizados
- Disponibilizar funções de resumo/agrupamento

Funções principais:

| Aba | Função | Objetivo |
|------|---------|-----------|
| **Geral** | `carregar_dados_geral()` | Processar tabela quantitativa (linha 2 é cabeçalho) |
| **Relacionados aos serviços** | `carregar_dados_relacionamento()` | Processar tabela complementar |
| **Processos** | `carregar_mapa_processos()` | Interpretar mapa visual hierárquico |

---

## **2. `dash.py` — Interface Streamlit**

O dashboard apresenta 3 abas:

1. **Geral**
2. **Relacionados aos serviços**
3. **Processos (Mapa Hierárquico)**

Cada aba contém:

- Indicadores
- Gráficos Altair
- Tabelas detalhadas
- Filtros dinâmicos
- Opções de exportação

---

# 📄 Estrutura esperada da planilha

A planilha deve conter três abas:

---

## **Aba “Geral”**
- Cabeçalho na linha **2**
- Colunas:
  - CATEGORIA DO PROCESSO
  - MACRO-PROCESSO
  - PROCESSO
  - SUB- PROCESSO
  - STATUS
  - QTDE PROCESSOS
  - QTDE SUB PROC
  - QTDE TOTAL
  - DOCUMENTO

---

## **Aba “Relacionados aos serviços”**
- Cabeçalho na linha **1**
- Estrutura idêntica à aba Geral
- Células mescladas são tratadas automaticamente

---

## **Aba “Processos”**
Mapa hierárquico estruturado visualmente:

- Coluna B → Categoria
- Coluna C → Macroprocesso
- Coluna D → Processo
- Coluna E → Subprocesso

O sistema converte automaticamente esse mapa em uma tabela limpa.

---

# 🧠 Funcionamento interno

Funções de resumo:

- `resumo_por_status(df)`
- `resumo_por_categoria(df)`
- `resumo_por_macro(df)`

Elas retornam DataFrames prontos para uso em gráficos e tabelas.

---

# 🖥️ Executando o dashboard

1. Coloque o arquivo `processos.xlsx` na mesma pasta do projeto.
2. Instale dependências:

```
pip install -r requirements.txt
```

3. Execute:

```
streamlit run dash.py
```

Acesse no navegador:

```
http://localhost:8501
```

---

# 📦 requirements.txt

```
pandas
openpyxl
streamlit
altair
```

---

# 🧱 Extensões futuras

- Suporte a upload dinâmico de planilhas
- Exportação JSON da hierarquia
- Gráficos avançados (sunburst, treemap)
- Cache com `st.cache_data`
- API REST para integração externa

---

# 🧩 Manutenção e Ajustes

- Alterar nomes das abas → ajustar `sheet_name=` em `dados.py`
- Alterar linha do cabeçalho → mudar `header=`
- Alterar colunas → atualizar:
  - `RAW_COLS`
  - `RENAME_MAP`

---

# ✔️ Documentação pronta para novos desenvolvedores

Este README fornece todos os detalhes técnicos necessários para continuidade e manutenção do projeto.
