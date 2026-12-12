# Painel de produção com IA generativa

Desenvolvi este painel em **Python, Pandas e Streamlit** como projeto final do curso *Inteligências Artificiais Generativas Aplicadas à Programação – ChatGPT*, do SENAI.

O painel valida o CSV, calcula indicadores e compara a produção por setor e operador. Um chat opcional responde a perguntas sobre os dados. **Os indicadores e os gráficos funcionam sem chave de API.**

## Onde houve mais refugos?

Entre 1 e 4 de abril de 2026, a [base fictícia](data/dados_producao.csv) registrou **11.700 peças boas e 363 refugos**. Para calcular a taxa global, dividi os 363 refugos pelo total de 12.063 peças produzidas. O resultado foi **3,01%**.

![Taxa de refugo em Plásticos de 4,40%, em Usinagem de 3,20% e em Corte de 1,05%. A taxa global foi de 3,01%.](assets/refugos.svg)

O setor de **Plásticos** concentrou 172 dos 363 refugos e teve a maior taxa de descarte, **4,40%**. Eu começaria comparando os horários da Injetora A, que produziu 160 das 172 peças descartadas no setor. Os quatro dias de dados indicam onde investigar, mas ainda faltam informações para determinar a causa.

<details>
<summary>Reproduzir a comparação por setor com Pandas</summary>

Com as dependências instaladas, execute o trecho a partir da raiz do repositório. Ele usa o mesmo CSV do painel para calcular as taxas do gráfico acima.

```python
import pandas as pd

dados = pd.read_csv("data/dados_producao.csv")
setores = dados.groupby("Setor")[["PeçasBoas", "Defeitos"]].sum()
total = setores["PeçasBoas"] + setores["Defeitos"]
setores["Taxa (%)"] = setores["Defeitos"].div(total.where(total > 0)).mul(100)
print(setores.sort_values("Taxa (%)", ascending=False).round(2))
```

</details>

## Como executar

Use Python 3.10 ou superior. Para baixar o código com Git e criar um ambiente virtual, execute os comandos abaixo.

```bash
git clone https://github.com/Kauanribeiro015/dashboard-producao-ia-senai.git
cd dashboard-producao-ia-senai
python -m venv .venv
```

Ative o ambiente com `source .venv/bin/activate` no Linux ou macOS. No PowerShell do Windows, use `.\.venv\Scripts\Activate.ps1`. Depois instale as dependências e inicie a aplicação.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abra o endereço local indicado pelo Streamlit. Com o arquivo de exemplo, confira os totais acima e os **10.920 minutos de produção**.

## Como o painel funciona

- [Validação do CSV](app.py#L41-L62) — confere as colunas obrigatórias, campos vazios, valores negativos, datas e horários.
- [Indicadores](app.py#L89-L99) — calcula peças boas, refugos, tempo de produção e taxa de erro global.
- [Gráficos](app.py#L104-L144) — agrupa peças boas por setor e por operador com Pandas e gera os gráficos com Seaborn e Matplotlib.
- [Chat](app.py#L222-L288) — usa o SDK da OpenAI para enviar o contexto do CSV e as mensagens recentes ao modelo GPT-4o mini.

## Como experimentar o chat

No painel, selecione um provedor e informe a credencial no campo protegido.

| Provedor | Credencial |
| --- | --- |
| [GitHub Models](https://docs.github.com/en/github-models/quickstart) | Token pessoal do GitHub com permissão para Models |
| [OpenAI API](https://developers.openai.com/api/docs/) | Chave de API da OpenAI |

Experimente perguntar **“Quantos refugos houve em cada setor?”** e compare a resposta com as somas do CSV. Plásticos teve 172, Usinagem teve 157 e Corte teve 34.

## Dados e privacidade

Os dados são fictícios. Ao usar o chat, a aplicação envia o conteúdo do CSV ao provedor escolhido como contexto. Use dados de exemplo e mantenha as credenciais fora do repositório. O histórico fica na sessão do Streamlit e pode ser apagado em **Limpar chat**.

Projeto acadêmico independente. A marca e o logotipo do SENAI pertencem aos respectivos titulares. O uso do logotipo identifica o contexto do curso.

[Outros projetos de Kauan Ribeiro](https://github.com/Kauanribeiro015)
