import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from faker import Faker
from datetime import datetime
import random

# ======================================================
# CONFIGURAÇÕES
# ======================================================

st.set_page_config(
    page_title="Simulador ERP + CRM + SCM",
    layout="wide"
)

fake = Faker('pt_BR') 

# ======================================================
# BASE DE PRODUTOS
# ======================================================

if 'produtos' not in st.session_state:

    st.session_state.produtos = pd.DataFrame({
        'Produto': [
            'Notebook',
            'Mouse',
            'Teclado',
            'Monitor',
            'Impressora'
        ],
        'Preco': [
            3500,
            80,
            150,
            1200,
            900
        ],
        'Estoque': [
            20,
            100,
            70,
            30,
            15
        ],
        'LeadTime': [
            5,
            2,
            3,
            7,
            6
        ],
        'Fornecedor': [
            'TechSupplier',
            'Peripherals Inc',
            'Peripherals Inc',
            'DisplayTech',
            'PrintCorp'
        ]
    })

# ======================================================
# SESSION STATE
# ======================================================

if 'clientes' not in st.session_state:

    st.session_state.clientes = pd.DataFrame(columns=[
        'ID',
        'Nome',
        'Cidade',
        'Total_Compras'
    ])

if 'pedidos' not in st.session_state:

    st.session_state.pedidos = pd.DataFrame(columns=[
        'Pedido_ID',
        'Cliente',
        'Produto',
        'Quantidade',
        'Valor_Total',
        'Status',
        'Data'
    ])

if 'financeiro' not in st.session_state:

    st.session_state.financeiro = []

# ======================================================
# TÍTULO
# ======================================================

st.title("📦 Simulador Integrado SCM + CRM + ERP")

st.markdown("""
Esta aplicação demonstra na prática como sistemas empresariais trabalham integrados:

- 🚚 SCM (Supply Chain Management)
- 👥 CRM (Customer Relationship Management)
- 💰 ERP (Enterprise Resource Planning)
""")

# ======================================================
# SIDEBAR
# ======================================================

modulo = st.sidebar.radio(
    "Selecione o módulo:",
    [
        "Dashboard Geral",
        "CRM",
        "Pedidos",
        "SCM / Estoque",
        "ERP / Financeiro",
        "Simulação Automática"
    ]
)

# ======================================================
# DASHBOARD
# ======================================================

if modulo == "Dashboard Geral":

    st.header("📊 Indicadores Gerais")

    total_clientes = len(st.session_state.clientes)
    total_pedidos = len(st.session_state.pedidos)

    receita_total = 0

    if len(st.session_state.pedidos) > 0:
        receita_total = st.session_state.pedidos['Valor_Total'].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Clientes", total_clientes)
    col2.metric("Pedidos", total_pedidos)
    col3.metric("Receita Total", f"R$ {receita_total:,.2f}")

    st.subheader("📦 Estoque Atual")

    fig = px.bar(
        st.session_state.produtos,
        x='Produto',
        y='Estoque',
        color='Produto'
    )

    st.plotly_chart(fig, use_container_width=True)

# ======================================================
# CRM
# ======================================================

elif modulo == "CRM":

    st.header("👥 Sistema CRM")

    st.subheader("Cadastrar Cliente")

    with st.form("form_cliente"):

        nome = st.text_input("Nome")
        cidade = st.text_input("Cidade")

        cadastrar = st.form_submit_button("Cadastrar Cliente")

        if cadastrar:

            novo_cliente = {
                'ID': len(st.session_state.clientes) + 1,
                'Nome': nome,
                'Cidade': cidade,
                'Total_Compras': 0
            }

            st.session_state.clientes = pd.concat([
                st.session_state.clientes,
                pd.DataFrame([novo_cliente])
            ], ignore_index=True)

            st.success("Cliente cadastrado com sucesso!")

    st.subheader("📋 Clientes")

    st.dataframe(
        st.session_state.clientes,
        use_container_width=True
    )

    if len(st.session_state.clientes) > 0:

        fig = px.bar(
            st.session_state.clientes,
            x='Nome',
            y='Total_Compras',
            color='Cidade'
        )

        st.plotly_chart(fig, use_container_width=True)

# ======================================================
# PEDIDOS
# ======================================================

elif modulo == "Pedidos":

    st.header("🛒 Gestão de Pedidos")

    if len(st.session_state.clientes) == 0:

        st.warning("Cadastre clientes primeiro.")

    else:

        with st.form("form_pedido"):

            cliente = st.selectbox(
                "Cliente",
                st.session_state.clientes['Nome']
            )

            produto = st.selectbox(
                "Produto",
                st.session_state.produtos['Produto']
            )

            quantidade = st.number_input(
                "Quantidade",
                min_value=1,
                value=1
            )

            enviar = st.form_submit_button("Criar Pedido")

            if enviar:

                linha_produto = st.session_state.produtos[
                    st.session_state.produtos['Produto'] == produto
                ].iloc[0]

                estoque_atual = linha_produto['Estoque']

                if quantidade > estoque_atual:

                    st.error("❌ Estoque insuficiente!")

                else:

                    valor_total = quantidade * linha_produto['Preco']

                    pedido = {
                        'Pedido_ID': len(st.session_state.pedidos) + 1,
                        'Cliente': cliente,
                        'Produto': produto,
                        'Quantidade': quantidade,
                        'Valor_Total': valor_total,
                        'Status': 'Processando',
                        'Data': datetime.now()
                    }

                    st.session_state.pedidos = pd.concat([
                        st.session_state.pedidos,
                        pd.DataFrame([pedido])
                    ], ignore_index=True)

                    # Atualiza estoque
                    st.session_state.produtos.loc[
                        st.session_state.produtos['Produto'] == produto,
                        'Estoque'
                    ] -= quantidade

                    # Atualiza CRM
                    idx_cliente = st.session_state.clientes[
                        st.session_state.clientes['Nome'] == cliente
                    ].index[0]

                    st.session_state.clientes.loc[
                        idx_cliente,
                        'Total_Compras'
                    ] += valor_total

                    # Atualiza financeiro
                    st.session_state.financeiro.append({
                        'Tipo': 'Receita',
                        'Valor': valor_total,
                        'Descricao': f'Pedido de {produto}'
                    })

                    st.success("✅ Pedido criado com sucesso!")

    st.subheader("📋 Pedidos")

    st.dataframe(
        st.session_state.pedidos,
        use_container_width=True
    )

# ======================================================
# SCM
# ======================================================

elif modulo == "SCM / Estoque":

    st.header("🚚 Gestão da Cadeia de Suprimentos")

    st.subheader("📦 Estoque")

    st.dataframe(
        st.session_state.produtos,
        use_container_width=True
    )

    produtos_baixos = st.session_state.produtos[
        st.session_state.produtos['Estoque'] < 20
    ]

    if len(produtos_baixos) > 0:

        st.warning("⚠️ Produtos com estoque baixo!")

        for idx, row in produtos_baixos.iterrows():

            st.write(
                f"{row['Produto']} | Estoque Atual: {row['Estoque']}"
            )

            if st.button(f"Repor {row['Produto']}"):

                reposicao = random.randint(20, 100)

                st.session_state.produtos.loc[
                    idx,
                    'Estoque'
                ] += reposicao

                custo = reposicao * row['Preco'] * 0.5

                st.session_state.financeiro.append({
                    'Tipo': 'Despesa',
                    'Valor': custo,
                    'Descricao': f'Reposição de {row['Produto']}'
                })

                st.success(
                    f"{reposicao} unidades compradas do fornecedor!"
                )

    fig = px.bar(
        st.session_state.produtos,
        x='Produto',
        y='Estoque',
        color='Fornecedor'
    )

    st.plotly_chart(fig, use_container_width=True)

# ======================================================
# ERP
# ======================================================

elif modulo == "ERP / Financeiro":

    st.header("💰 ERP Financeiro")

    financeiro_df = pd.DataFrame(
        st.session_state.financeiro
    )

    if len(financeiro_df) > 0:

        st.dataframe(
            financeiro_df,
            use_container_width=True
        )

        receitas = financeiro_df[
            financeiro_df['Tipo'] == 'Receita'
        ]['Valor'].sum()

        despesas = financeiro_df[
            financeiro_df['Tipo'] == 'Despesa'
        ]['Valor'].sum()

        lucro = receitas - despesas

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Receitas",
            f"R$ {receitas:,.2f}"
        )

        col2.metric(
            "Despesas",
            f"R$ {despesas:,.2f}"
        )

        col3.metric(
            "Lucro",
            f"R$ {lucro:,.2f}"
        )

        resumo = pd.DataFrame({
            'Categoria': ['Receitas', 'Despesas'],
            'Valor': [receitas, despesas]
        })

        fig = px.pie(
            resumo,
            names='Categoria',
            values='Valor'
        )

        st.plotly_chart(fig, use_container_width=True)

    else:

        st.info("Nenhuma movimentação financeira.")

# ======================================================
# SIMULAÇÃO AUTOMÁTICA
# ======================================================

elif modulo == "Simulação Automática":

    st.header("🤖 Simulação Empresarial")

    quantidade = st.slider(
        "Quantidade de pedidos automáticos",
        1,
        100,
        20
    )

    if st.button("Executar Simulação"):

        # Criação automática de clientes
        for _ in range(10):

            cliente = {
                'ID': len(st.session_state.clientes) + 1,
                'Nome': fake.name(),
                'Cidade': fake.city(),
                'Total_Compras': 0
            }

            st.session_state.clientes = pd.concat([
                st.session_state.clientes,
                pd.DataFrame([cliente])
            ], ignore_index=True)

        nomes_clientes = st.session_state.clientes[
            'Nome'
        ].tolist()

        # Geração de pedidos
        for _ in range(quantidade):

            idx_produto = random.randint(
                0,
                len(st.session_state.produtos) - 1
            )

            produto_info = st.session_state.produtos.iloc[
                idx_produto
            ]

            qtd = random.randint(1, 5)

            if produto_info['Estoque'] >= qtd:

                cliente = random.choice(nomes_clientes)

                valor_total = qtd * produto_info['Preco']

                pedido = {
                    'Pedido_ID': len(st.session_state.pedidos) + 1,
                    'Cliente': cliente,
                    'Produto': produto_info['Produto'],
                    'Quantidade': qtd,
                    'Valor_Total': valor_total,
                    'Status': random.choice([
                        'Entregue',
                        'Em Transporte',
                        'Processando'
                    ]),
                    'Data': datetime.now()
                }

                st.session_state.pedidos = pd.concat([
                    st.session_state.pedidos,
                    pd.DataFrame([pedido])
                ], ignore_index=True)

                # Atualiza estoque
                st.session_state.produtos.loc[
                    st.session_state.produtos['Produto']
                    == produto_info['Produto'],
                    'Estoque'
                ] -= qtd

                # Atualiza cliente
                idx_cliente = st.session_state.clientes[
                    st.session_state.clientes['Nome'] == cliente
                ].index[0]

                st.session_state.clientes.loc[
                    idx_cliente,
                    'Total_Compras'
                ] += valor_total

                # Atualiza financeiro
                st.session_state.financeiro.append({
                    'Tipo': 'Receita',
                    'Valor': valor_total,
                    'Descricao': 'Pedido automático'
                })

        st.success("✅ Simulação concluída!")

        st.subheader("📋 Últimos Pedidos")

        st.dataframe(
            st.session_state.pedidos.tail(20),
            use_container_width=True
        )

        st.subheader("🏆 Clientes Mais Valiosos")

        ranking = st.session_state.clientes.sort_values(
            'Total_Compras',
            ascending=False
        ).head(10)

        fig = px.bar(
            ranking,
            x='Nome',
            y='Total_Compras'
        )

        st.plotly_chart(fig, use_container_width=True)

# ======================================================
# RODAPÉ
# ======================================================

st.markdown("---")

st.markdown("""
### 🎓 Conceitos demonstrados

#### CRM
- Cadastro de clientes
- Histórico de compras
- Customer Lifetime Value (CLV)

#### SCM
- Controle de estoque
- Reposição
- Lead Time
- Fornecedores

#### ERP
- Integração financeira
- Receitas e despesas
- Indicadores empresariais

#### Integração
- Pedido impacta estoque
- Estoque impacta compras
- Compras impactam finanças
- Clientes impactam receitas
""")