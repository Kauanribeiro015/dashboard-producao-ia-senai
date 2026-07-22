# Dashboard de Produção com IA Generativa

Projeto final do curso **Inteligências Artificiais Generativas Aplicadas à
Programação – ChatGPT**, do SENAI.

A aplicação usa Python e Streamlit para apresentar indicadores de produção
industrial e disponibilizar um analista virtual capaz de responder perguntas
sobre uma base de dados fictícia.

> Projeto acadêmico e independente. Os dados são fictícios e não representam
> pessoas, empresas ou operações reais.

## Funcionalidades

- Indicadores de peças boas, refugos, tempo de produção e taxa de erro;
- gráficos de produção por setor e desempenho por operador;
- chat contextual com o modelo OpenAI GPT-4o mini;
- acesso por GitHub Models ou diretamente pela OpenAI API;
- histórico da conversa durante a sessão;
- validação do arquivo CSV e mensagens de erro amigáveis.

## Tecnologias

- Python
- Streamlit
- Pandas
- Matplotlib e Seaborn
- SDK oficial da OpenAI

## Estrutura do projeto

```text
dashboard-producao-ia-senai/
├── app.py
├── requirements.txt
├── README.md
├── assets/
│   └── logo-senai.png
└── data/
    └── dados_producao.csv
```

## Como executar

Requer Python 3.10 ou superior.

```bash
git clone https://github.com/Kauanribeiro015/dashboard-producao-ia-senai.git
cd dashboard-producao-ia-senai
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

No Windows, use `.venv\Scripts\activate` para ativar o ambiente virtual.

O Streamlit mostrará um endereço local, normalmente `http://localhost:8501`.
Abra esse endereço no navegador.

## Habilitando o analista virtual

O painel e os gráficos funcionam sem credencial. Para usar o chat, escolha uma
das opções exibidas na aplicação.

### Opção 1: GitHub Models

Esta é a opção padrão do projeto:

1. crie um Personal Access Token (PAT) do GitHub com a permissão `models`;
2. execute a aplicação;
3. selecione **GitHub Models**;
4. informe o token no campo protegido.

Documentação: [GitHub Models Quickstart](https://docs.github.com/en/github-models/quickstart).

### Opção 2: OpenAI API

1. crie uma chave na plataforma da OpenAI;
2. selecione **OpenAI API** na aplicação;
3. informe a chave no campo protegido.

A credencial fica apenas na sessão da aplicação e não é gravada nos arquivos do
projeto. Nunca publique chaves, tokens, senhas ou arquivos `.env` no GitHub.

Documentação oficial: [OpenAI API](https://developers.openai.com/api/docs/).

## Dados e privacidade

O arquivo `data/dados_producao.csv` contém somente dados fictícios para fins
educacionais. Ao substituir esse arquivo, não utilize informações pessoais,
industriais ou confidenciais sem autorização.

O chat envia o conteúdo do CSV ao serviço de IA como contexto. Esta versão usa
contextualização direta; ela não implementa busca vetorial ou um pipeline RAG
completo.

## Observação sobre a marca

A marca e o logotipo SENAI pertencem aos seus respectivos titulares. O uso da
imagem neste repositório serve somente para identificar o contexto acadêmico do
projeto e não representa um produto oficial do SENAI.
