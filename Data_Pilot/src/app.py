
import pandas as pd
import plotly.express as px
import streamlit as st

from llm import ask_openrouter

from metrics import (
    ticket_medio,
    receita_por_mes,
    total_pedidos,
    receita_total,
    receita_top_cidades
)

# --------------------------------------------------
# CONFIGURAÇÃO
# --------------------------------------------------

st.set_page_config(
    page_title="DataPilot",
    page_icon=":material/analytics:",
    layout="wide"
)


# --------------------------------------------------
# CARREGAMENTO DOS DADOS
# --------------------------------------------------

def load_data():
    return pd.read_csv(
        "data_processed/sales_clean.csv",
        sep=";",
        decimal=","
    )


# --------------------------------------------------
# PAINEL DE CHAT
# --------------------------------------------------

def data_chat(df):

    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p {
            font-size: 0.95rem;
            line-height: 1.5;
        }

        [data-testid="stChatInput"] textarea {
            font-size: 0.95rem;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.subheader(
        ":material/forum: :violet[Converse com os dados]"
    )

    st.caption(
        "Pergunte sobre os indicadores de vendas."
    )

    # Inicializar histórico
    if "data_chat_messages" not in st.session_state:
        st.session_state["data_chat_messages"] = []

    messages = st.session_state["data_chat_messages"]

    # Exibir histórico
    for message in messages:

        with st.chat_message(
            message["role"],
            avatar=message.get("avatar")
        ):
            st.write(message["content"])

    # Campo de pergunta
    if question := st.chat_input(
        "Faça uma pergunta sobre os dados",
        key="data_chat_input"
    ):

        messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message(
            "assistant",
            avatar=":material/robot_2:"
        ):

            with st.spinner("Consultando os dados..."):

                try:
                    answer = ask_openrouter(
                        question,
                        df
                    )

                except Exception as e:
                    answer = f"Erro ao consultar os dados: {e}"

                st.write(answer)

        messages.append({
            "role": "assistant",
            "content": answer,
            "avatar": ":material/robot_2:"
        })


# --------------------------------------------------
# DASHBOARD PRINCIPAL
# --------------------------------------------------

def main():

    df = load_data()

    # ==============================================
    # SIDEBAR - CONTROLE E LINK PARA O CHAT
    # ==============================================

    with st.sidebar:

        # Link para acessar o chat
        st.markdown(
            """
            <a href="#converse-com-os-dados"
               style="
                   display: block;
                   padding: 10px;
                   color: #cba6f7;
                   text-decoration: none;
                   font-weight: 600;
                   font-size: 16px;
               ">
                💬 Converse com os dados
            </a>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # PAINEL DE CONTROLE
        st.subheader(":material/tune: Controle")

        st.caption("Filtre a visualização")

        categories = st.pills(
            "Categorias",
            sorted(df["categoria"].dropna().unique()),
            selection_mode="multi",
            width="stretch",
            key="categories"
        )

    # ==============================================
    # APLICAR FILTRO
    # ==============================================

    filtered_df = (
        df[df["categoria"].isin(categories)]
        if categories
        else df
    )

    data = receita_por_mes(filtered_df)

    # ==============================================
    # ÁREA PRINCIPAL - DASHBOARD
    # ==============================================

    # CABEÇALHO
    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center"
    ):

        with st.container(gap="xxsmall"):

            st.title(
                ":material/space_dashboard: :violet[DataPilot]",
                anchor=False
            )

            st.caption(
                "Visão consolidada das vendas por categoria e período."
            )

        st.badge(
            "Painel de vendas",
            icon=":material/space_dashboard:",
            color="violet"
        )

    st.space("small")

    # ==============================================
    # INDICADORES
    # ==============================================

    revenue_panel, secondary_panel = st.columns([1.65, 1])

    revenue_panel.metric(
        ":violet-badge[:material/paid: Receita total]",
        f"R$ {receita_total(filtered_df):,.2f}",
        border=True,
        height=200,
        chart_data=data["receita"],
        chart_type="area",
        delta_color="normal"
    )

    with secondary_panel:

        st.metric(
            ":blue-badge[:material/receipt_long: Pedidos]",
            total_pedidos(filtered_df),
            border=True,
            height=132
        )

        st.metric(
            ":green-badge[:material/analytics: Ticket médio]",
            f"R$ {ticket_medio(filtered_df):,.2f}",
            border=True,
            height=132
        )

    st.space("small")

    # ==============================================
    # GRÁFICO - RECEITA POR MÊS
    # ==============================================

    fig = px.line(
        data,
        x="mes",
        y="receita",
        markers=True
    )

    fig.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b4befe", "size": 7},
        fill="tozeroy",
        fillcolor="rgba(203, 166, 247, 0.08)"
    )

    fig.update_layout(
        height=300,
        margin={
            "l": 20,
            "r": 20,
            "t": 20,
            "b": 16
        },
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=None
    )

    fig.update_yaxes(
        tickprefix="R$ ",
        tickformat="~s"
    )

    with st.container(border=True):

        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center"
        ):

            st.subheader(
                ":material/show_chart: Receita por mês"
            )

            st.badge("Mensal", color="blue")

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": False,
                "scrollZoom": False
            }
        )

    # ==============================================
    # GRÁFICO - TOP 5 CIDADES QUE MAIS VENDEM
    # ==============================================

    cidades = receita_top_cidades(filtered_df)

    fig_cidades = px.bar(
        cidades,
        x="receita",
        y="cidade",
        orientation="h",
        text="receita"
    )

    fig_cidades.update_traces(
        marker={
            "color": "#cba6f7"
        },
        texttemplate="%{x:.2f}",
        textposition="outside",
        textfont={
            "color": "#ffffff",
            "size": 10
        },
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Receita: %{x:.2f}"
            "<extra></extra>"
        )
    )

    fig_cidades.update_layout(
        height=370,
        margin={
            "l": 20,
            "r": 80,
            "t": 20,
            "b": 20
        },
        xaxis_title=None,
        yaxis_title=None,
        showlegend=False,
        yaxis={
            "categoryorder": "total ascending"
        }
    )

    fig_cidades.update_xaxes(
        tickprefix="R$ ",
        tickformat="~s"
    )

    with st.container(border=True):

        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center"
        ):

            st.subheader(
                ":material/location_city: Top 5 cidades que mais vendem"
            )

            st.badge(
                "Ranking",
                color="violet"
            )

        st.plotly_chart(
            fig_cidades,
            width="stretch",
            config={
                "displayModeBar": False,
                "scrollZoom": False
            }
        )
    
    # ==============================================
    # CHAT - ABAIXO DO GRÁFICO
    # ==============================================

    st.markdown(
        '<div id="converse-com-os-dados"></div>',
        unsafe_allow_html=True
    )

    st.space("medium")

    with st.container(border=True):

        data_chat(filtered_df)


# --------------------------------------------------
# EXECUÇÃO
# --------------------------------------------------

if __name__ == "__main__":
    main()
