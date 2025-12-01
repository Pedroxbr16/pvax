import streamlit as st
import altair as alt
import io

from dados import (
    carregar_dados_geral,
    carregar_dados_relacionamento,
    carregar_mapa_processos,
    resumo_por_status,
    resumo_por_categoria,
    resumo_por_macro,
)

st.set_page_config(
    page_title="Dashboard de Processos",
    layout="wide",
)

st.title("📊 Dashboard de Processos")


CAMINHO_PLANILHA = "processos.xlsx"  # ajuste se o arquivo tiver outro nome

# =========================
# CARREGAMENTO DOS DADOS
# =========================

erro_geral = erro_rel = erro_proc = None
df_geral = df_rel = df_proc = None

try:
    df_geral = carregar_dados_geral(CAMINHO_PLANILHA)
except Exception as e:
    erro_geral = e

try:
    df_rel = carregar_dados_relacionamento(CAMINHO_PLANILHA)
except Exception as e:
    erro_rel = e

try:
    df_proc = carregar_mapa_processos(CAMINHO_PLANILHA)
except Exception as e:
    erro_proc = e

if erro_geral:
    st.error(
        f"""❌ Erro ao carregar a aba **Geral**.

Verifique se a aba existe e se a estrutura das colunas está correta.

Detalhes técnicos:
`{erro_geral}`
"""
    )
    st.stop()

if erro_rel:
    st.warning(
        f"""⚠️ Não foi possível carregar a aba **Relacionados aos serviços**.

O dashboard da aba Geral irá funcionar normalmente.

Detalhes:
`{erro_rel}`
"""
    )

if erro_proc:
    st.warning(
        f"""⚠️ Não foi possível carregar a aba **Processos** (mapa visual).

A aba de mapa hierárquico ficará indisponível.

Detalhes:
`{erro_proc}`
"""
    )

st.success(f"Planilha `{CAMINHO_PLANILHA}` carregada com sucesso.")

# =========================
# ABAS
# =========================

tab_geral, tab_rel, tab_proc = st.tabs(
    ["Geral", "Relacionados aos serviços", "Processos"]
)

# -------------------------------------
# ABA GERAL
# -------------------------------------
with tab_geral:
    st.subheader("Visão Geral")

    with st.expander("Filtros – Geral", expanded=True):
        categoria_sel = st.multiselect(
            "Categoria do Processo",
            options=sorted(df_geral["categoria_processo"].dropna().unique()),
        )

        macro_sel = st.multiselect(
            "Macro-processo",
            options=sorted(df_geral["macro_processo"].dropna().unique()),
        )

        status_sel = st.multiselect(
            "Status",
            options=sorted(df_geral["status"].dropna().unique()),
        )

    df_g = df_geral.copy()

    if categoria_sel:
        df_g = df_g[df_g["categoria_processo"].isin(categoria_sel)]

    if macro_sel:
        df_g = df_g[df_g["macro_processo"].isin(macro_sel)]

    if status_sel:
        df_g = df_g[df_g["status"].isin(status_sel)]

    # Indicadores
    st.subheader("📌 Indicadores – Geral")

    total_processos = df_g["qtde_processos"].sum()
    total_sub_proc = df_g["qtde_sub_proc"].sum()
    total_geral = df_g["qtde_total"].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Processos", f"{int(total_processos):,}".replace(",", "."))
    col2.metric("Total de Subprocessos", f"{int(total_sub_proc):,}".replace(",", "."))
    col3.metric("Quantidade Total", f"{int(total_geral):,}".replace(",", "."))

    st.markdown("---")

    # Gráficos
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Distribuição por Status")
        df_status = resumo_por_status(df_g)
        if not df_status.empty:
            chart_status = (
                alt.Chart(df_status)
                .mark_bar()
                .encode(
                    x=alt.X("status:N", sort="-y", title="Status"),
                    y=alt.Y("qtde_total:Q", title="Qtde Total"),
                    tooltip=["status", "qtde_processos", "qtde_sub_proc", "qtde_total"],
                )
            )
            st.altair_chart(chart_status, use_container_width=True)
        else:
            st.write("Sem dados para o filtro selecionado.")

    with col_b:
        st.subheader("Distribuição por Categoria do Processo")
        df_cat = resumo_por_categoria(df_g)
        if not df_cat.empty:
            chart_cat = (
                alt.Chart(df_cat)
                .mark_bar()
                .encode(
                    x=alt.X("categoria_processo:N", sort="-y", title="Categoria"),
                    y=alt.Y("qtde_total:Q", title="Qtde Total"),
                    tooltip=[
                        "categoria_processo",
                        "qtde_processos",
                        "qtde_sub_proc",
                        "qtde_total",
                    ],
                )
            )
            st.altair_chart(chart_cat, use_container_width=True)
        else:
            st.write("Sem dados para o filtro selecionado.")

    st.markdown("---")

    st.subheader("Resumo por Macro-processo")
    df_macro_g = resumo_por_macro(df_g)
    st.dataframe(df_macro_g, use_container_width=True)

    st.markdown("---")

    st.subheader("📄 Dados detalhados – Geral")
    st.dataframe(df_g, use_container_width=True)


# -------------------------------------
# ABA RELACIONADOS AOS SERVIÇOS
# -------------------------------------
with tab_rel:
    if df_rel is None:
        st.write("A aba 'Relacionados aos serviços' não pôde ser carregada.")
    else:
        st.subheader("Visão – Relacionados aos serviços")

        with st.expander("Filtros – Relacionados aos serviços", expanded=True):
            macro_rel_sel = st.multiselect(
                "Macro-processo",
                options=sorted(df_rel["macro_processo"].dropna().unique()),
            )

            status_rel_sel = st.multiselect(
                "Status",
                options=sorted(df_rel["status"].dropna().unique()),
            )

        df_r = df_rel.copy()

        if macro_rel_sel:
            df_r = df_r[df_r["macro_processo"].isin(macro_rel_sel)]

        if status_rel_sel:
            df_r = df_r[df_r["status"].isin(status_rel_sel)]

        st.subheader("📌 Indicadores – Relacionados aos serviços")

        total_processos_r = df_r["qtde_processos"].sum()
        total_sub_proc_r = df_r["qtde_sub_proc"].sum()
        total_geral_r = df_r["qtde_total"].sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Total de Processos", f"{int(total_processos_r):,}".replace(",", "."))
        c2.metric("Total de Subprocessos", f"{int(total_sub_proc_r):,}".replace(",", "."))
        c3.metric("Quantidade Total", f"{int(total_geral_r):,}".replace(",", "."))

        st.markdown("---")

        st.subheader("Soma de QTDE TOTAL por Macro-processo")
        df_macro_r = resumo_por_macro(df_r)[["macro_processo", "qtde_total"]]

        if not df_macro_r.empty:
            chart_macro = (
                alt.Chart(df_macro_r)
                .mark_bar()
                .encode(
                    x=alt.X("macro_processo:N", sort="-y", title="Macro-processo"),
                    y=alt.Y("qtde_total:Q", title="Qtde Total"),
                    tooltip=["macro_processo", "qtde_total"],
                )
            )
            st.altair_chart(chart_macro, use_container_width=True)
        else:
            st.write("Sem dados para o filtro selecionado.")

        st.markdown("---")

        st.subheader("📄 Dados detalhados – Relacionados aos serviços")
        st.dataframe(df_r, use_container_width=True)


# -------------------------------------
# ABA PROCESSOS (MAPA)
# -------------------------------------
with tab_proc:
    if df_proc is None:
        st.write("A aba 'Processos' (mapa) não pôde ser carregada.")
    else:
        st.subheader("Mapa de Processos (hierarquia)")

        with st.expander("Filtros – Processos", expanded=True):
            cat_p_sel = st.multiselect(
                "Categoria",
                options=sorted(df_proc["categoria_processo"].dropna().unique()),
            )
            macro_p_sel = st.multiselect(
                "Macro-processo",
                options=sorted(df_proc["macro_processo"].dropna().unique()),
            )

        df_p = df_proc.copy()

        if cat_p_sel:
            df_p = df_p[df_p["categoria_processo"].isin(cat_p_sel)]

        if macro_p_sel:
            df_p = df_p[df_p["macro_processo"].isin(macro_p_sel)]

        # Indicadores simples
        st.subheader("📌 Indicadores – Processos (mapa)")

        n_cat = df_p["categoria_processo"].nunique()
        n_macro = df_p["macro_processo"].nunique()
        n_proc = df_p["processo"].nunique()
        n_sub = df_p["sub_processo"].nunique()

        p1, p2, p3, p4 = st.columns(4)
        p1.metric("Categorias", n_cat)
        p2.metric("Macro-processos", n_macro)
        p3.metric("Processos", n_proc)
        p4.metric("Subprocessos", n_sub)

        st.markdown("---")

        st.subheader("Quantidade de linhas por Macro-processo")
        df_macro_p = (
            df_p.groupby("macro_processo")
            .size()
            .reset_index(name="qtde_linhas")
            .sort_values("qtde_linhas", ascending=False)
        )

        if not df_macro_p.empty:
            chart_proc_macro = (
                alt.Chart(df_macro_p)
                .mark_bar()
                .encode(
                    x=alt.X("macro_processo:N", sort="-y", title="Macro-processo"),
                    y=alt.Y("qtde_linhas:Q", title="Qtde (processos/subprocessos)"),
                    tooltip=["macro_processo", "qtde_linhas"],
                )
            )
            st.altair_chart(chart_proc_macro, use_container_width=True)
        else:
            st.write("Sem dados para exibir.")

        st.markdown("---")

        st.subheader("📄 Tabela hierárquica – Processos")
        st.dataframe(df_p, use_container_width=True)

        # Exportação CSV
        csv_buffer = io.StringIO()
        df_p.to_csv(csv_buffer, index=False, sep=";")
        st.download_button(
            label="⬇️ Baixar mapa de processos (CSV ;)",
            data=csv_buffer.getvalue(),
            file_name="mapa_processos.csv",
            mime="text/csv",
        )
