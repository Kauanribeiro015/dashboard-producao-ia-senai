from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from openai import APIConnectionError, AuthenticationError, OpenAI, RateLimitError


BASE_DIR = Path(__file__).resolve().parent
CAMINHO_DADOS = BASE_DIR / "data" / "dados_producao.csv"
CAMINHO_LOGO = BASE_DIR / "assets" / "logo-senai.png"
COLUNAS_OBRIGATORIAS = {
    "Data",
    "Hora",
    "Tempo_Produção",
    "Máquina",
    "PeçasBoas",
    "Defeitos",
    "Setor",
    "Operador",
}
COLUNAS_NUMERICAS = ("Tempo_Produção", "PeçasBoas", "Defeitos")
PROVEDOR_GITHUB = "GitHub Models"
PROVEDOR_OPENAI = "OpenAI API"
MODELOS_IA = {
    PROVEDOR_GITHUB: "openai/gpt-4o-mini",
    PROVEDOR_OPENAI: "gpt-4o-mini",
}
MAX_MENSAGENS_CONTEXTO = 12


st.set_page_config(
    page_title="Dashboard de Produção com IA",
    page_icon="🏭",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def carregar_dados(caminho: Path, versao_arquivo: float) -> pd.DataFrame:
    """Carrega e valida o CSV; a versão invalida o cache quando ele muda."""
    del versao_arquivo
    tabela = pd.read_csv(caminho)

    colunas_faltantes = COLUNAS_OBRIGATORIAS.difference(tabela.columns)
    if colunas_faltantes:
        nomes = ", ".join(sorted(colunas_faltantes))
        raise ValueError(f"Colunas ausentes no CSV: {nomes}")

    if tabela[list(COLUNAS_OBRIGATORIAS)].isnull().any().any():
        raise ValueError("O CSV contém valores vazios em colunas obrigatórias.")

    for coluna in COLUNAS_NUMERICAS:
        tabela[coluna] = pd.to_numeric(tabela[coluna], errors="raise")

    if (tabela[list(COLUNAS_NUMERICAS)] < 0).any().any():
        raise ValueError("As colunas numéricas não podem conter valores negativos.")

    tabela["Data"] = pd.to_datetime(tabela["Data"], errors="raise")
    pd.to_datetime(tabela["Hora"], format="%H:%M", errors="raise")
    return tabela


if not CAMINHO_DADOS.exists():
    st.error(f"Arquivo de dados não encontrado: {CAMINHO_DADOS}")
    st.stop()

try:
    versao_dados = CAMINHO_DADOS.stat().st_mtime
    df = carregar_dados(CAMINHO_DADOS, versao_dados)
except (OSError, ValueError, pd.errors.ParserError) as erro:
    st.error(f"Não foi possível carregar os dados: {erro}")
    st.stop()

if df.empty:
    st.warning("O arquivo de dados está vazio.")
    st.stop()


if CAMINHO_LOGO.exists():
    st.image(str(CAMINHO_LOGO), width=368)

st.title("🏭 Centro de Controle de Produção com IA Generativa")
st.markdown("Monitoramento de indicadores por **setor** e **operador**.")
st.divider()


total_boas = int(df["PeçasBoas"].sum())
total_defeitos = int(df["Defeitos"].sum())
tempo_total = int(df["Tempo_Produção"].sum())
total_pecas = total_boas + total_defeitos
taxa_erro = (total_defeitos / total_pecas * 100) if total_pecas else 0.0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total de peças boas", f"{total_boas:,}".replace(",", "."))
c2.metric("Total de refugos", f"{total_defeitos:,}".replace(",", "."))
c3.metric("Tempo produzindo", f"{tempo_total:,} min".replace(",", "."))
c4.metric("Taxa de erro global", f"{taxa_erro:.2f}%")

st.divider()


g1, g2 = st.columns(2)

with g1:
    st.subheader("📦 Produção por setor")
    producao_setor = df.groupby("Setor", as_index=False)["PeçasBoas"].sum()
    fig1, ax1 = plt.subplots(figsize=(8, 4))
    sns.barplot(
        data=producao_setor,
        x="Setor",
        y="PeçasBoas",
        hue="Setor",
        palette="viridis",
        legend=False,
        ax=ax1,
    )
    ax1.set_xlabel("Setor")
    ax1.set_ylabel("Peças boas")
    st.pyplot(fig1)
    plt.close(fig1)

with g2:
    st.subheader("👤 Desempenho por operador")
    producao_operador = (
        df.groupby("Operador", as_index=False)["PeçasBoas"]
        .sum()
        .sort_values("PeçasBoas", ascending=False)
    )
    fig2, ax2 = plt.subplots(figsize=(8, 4))
    sns.barplot(
        data=producao_operador,
        x="PeçasBoas",
        y="Operador",
        hue="Operador",
        palette="magma",
        legend=False,
        ax=ax2,
    )
    ax2.set_xlabel("Peças boas")
    ax2.set_ylabel("Operador")
    st.pyplot(fig2)
    plt.close(fig2)

st.divider()


st.subheader("🤖 Analista virtual de produção")
st.caption(
    "O chat usa o modelo OpenAI GPT-4o mini e recebe os dados fictícios do CSV "
    "como contexto."
)

col_info, col_limpar = st.columns([0.8, 0.2])
with col_info:
    st.markdown("Faça perguntas sobre setores, operadores, produção e defeitos.")
with col_limpar:
    if st.button("Limpar chat", icon=":material/delete:", width="stretch"):
        st.session_state.pop("historico_chat", None)
        st.rerun()

provedor_ia = st.segmented_control(
    "Escolha como acessar o modelo",
    options=[PROVEDOR_GITHUB, PROVEDOR_OPENAI],
    default=PROVEDOR_GITHUB,
    key="provedor_ia",
    width="stretch",
)

if provedor_ia == PROVEDOR_GITHUB:
    rotulo_credencial = "Token do GitHub (PAT)"
    ajuda_credencial = (
        "Use um Personal Access Token do GitHub com a permissão 'models'. "
        "O token fica somente nesta sessão."
    )
    texto_sem_credencial = (
        "Informe um token do GitHub com permissão para Models para habilitar o chat."
    )
else:
    rotulo_credencial = "Chave da API da OpenAI"
    ajuda_credencial = (
        "Use uma chave criada na plataforma da OpenAI. A chave fica somente "
        "nesta sessão."
    )
    texto_sem_credencial = (
        "Informe uma chave da API da OpenAI para habilitar o chat."
    )

credencial_ia = st.text_input(
    rotulo_credencial,
    type="password",
    help=ajuda_credencial,
    key=f"credencial_{provedor_ia}",
)
credencial_ia = credencial_ia.strip()

credencial_incompativel = (
    provedor_ia == PROVEDOR_OPENAI
    and credencial_ia.startswith(("ghp_", "github_pat_"))
) or (
    provedor_ia == PROVEDOR_GITHUB
    and credencial_ia.startswith(("sk-", "sk-proj-"))
)

if credencial_incompativel:
    st.error(
        "A credencial parece pertencer ao outro serviço. Selecione a opção "
        "correta acima e tente novamente."
    )
elif not credencial_ia:
    st.info(texto_sem_credencial)
else:
    configuracao_cliente = {
        "api_key": credencial_ia,
        "timeout": 30.0,
        "max_retries": 2,
    }
    if provedor_ia == PROVEDOR_GITHUB:
        configuracao_cliente["base_url"] = "https://models.github.ai/inference"

    cliente = OpenAI(**configuracao_cliente)

    if st.session_state.get("versao_dados_chat") != versao_dados:
        st.session_state.pop("historico_chat", None)
        st.session_state["versao_dados_chat"] = versao_dados

    if st.session_state.get("provedor_historico") != provedor_ia:
        st.session_state.pop("historico_chat", None)
        st.session_state["provedor_historico"] = provedor_ia

    if "historico_chat" not in st.session_state:
        dados_texto = df.to_csv(index=False)
        contexto_sistema = f"""Você é um analista industrial sênior.
Os dados abaixo são fictícios e representam a produção de uma fábrica:

{dados_texto}

Ajude o usuário a identificar gargalos, operadores com melhor desempenho e
falhas por setor. Baseie as respostas apenas nos dados fornecidos. Quando não
houver informação suficiente, diga isso claramente. Responda em português de
forma clara, prestativa e direta."""

        st.session_state["historico_chat"] = [
            {"role": "system", "content": contexto_sistema},
            {
                "role": "assistant",
                "content": (
                    "Olá! Posso analisar os dados fictícios de produção. "
                    "O que você gostaria de saber?"
                ),
            },
        ]

    historico = st.session_state["historico_chat"]

    for mensagem in historico:
        if mensagem["role"] != "system":
            with st.chat_message(mensagem["role"]):
                st.markdown(mensagem["content"])

    pergunta = st.chat_input(
        "Ex.: Qual operador teve mais defeitos no setor de Usinagem?",
        submit_mode="disable",
    )

    if pergunta:
        historico.append({"role": "user", "content": pergunta})

        with st.chat_message("user"):
            st.markdown(pergunta)

        mensagens_api = [historico[0], *historico[1:][-MAX_MENSAGENS_CONTEXTO:]]

        try:
            with st.chat_message("assistant"):
                with st.spinner("Analisando os dados..."):
                    resposta = cliente.chat.completions.create(
                        model=MODELOS_IA[provedor_ia],
                        messages=mensagens_api,
                    )
                    texto_ia = resposta.choices[0].message.content

                if not texto_ia:
                    texto_ia = "O modelo não retornou uma resposta. Tente novamente."

                st.markdown(texto_ia)

            historico.append({"role": "assistant", "content": texto_ia})
        except AuthenticationError:
            if provedor_ia == PROVEDOR_GITHUB:
                st.error(
                    "O GitHub recusou o token. Crie um PAT com a permissão "
                    "'models' e tente novamente."
                )
            else:
                st.error(
                    "A OpenAI recusou a chave. Confirme se ela foi criada na "
                    "plataforma da OpenAI; tokens do GitHub não funcionam nesta opção."
                )
        except RateLimitError:
            st.error(
                "O serviço recusou a solicitação por limite de uso. Verifique os "
                "limites ou créditos da conta e tente novamente."
            )
        except APIConnectionError:
            st.error(
                "Não foi possível conectar ao serviço de IA. Verifique a internet "
                "e tente novamente."
            )
        except Exception as erro:
            st.error(
                "Não foi possível consultar o serviço de IA. "
                f"Tipo do erro: {type(erro).__name__}."
            )
