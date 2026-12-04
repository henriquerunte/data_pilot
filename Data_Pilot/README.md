# Author: Henrique Runte de Mattos
# Data: 04/12/2026
# Projeto: Data Pilot

Dashboard interativo de análise de vendas desenvolvido em **Python**,
utilizando as bibliotecas **Streamlit**, **Pandas**, **Plotly**, **logging** e 
integração com modelos de linguagem via **OpenRouter**.

## 1. O que o Data Pilot faz

O Data Pilot é um sistema interativo que permite acompanhar indicadores 
comerciais, consultar os dados de vendas e fazer perguntas sobre os dados
disponibilizados para obter respostas sobre as vendas realizadas.

Principais funcionalidades:
-   Permite filtrar os dados por categoria.
-   Exibe dados de **receita total**, a **quantidade de pedidos** e 
    o **ticket médio**.
-   Apresenta o gráfico de **receita por mês**.
-   Apresenta um gráfico com as **cinco cidades que mais vendem**,
-   Inclui o chat **"Converse com os dados"**, que recebe perguntas em
    linguagem natural e utiliza o modelo configurado no OpenRouter para
    responder com base nos dados carregados, considerando a receita e os
    filtros aplicados no dashboard.
-   Disponibiliza informação de log para verificação das ferramentas 
    (function Calling) de acordo com a necessidade do negocio


### Origem dos dados

Os dados são lidos do arquivo: data_processed/sales_clean.csv

``` python
df = pd.read_csv(
    "data_processed/sales_clean.csv",
    sep=";",
    decimal=","
)
```

Para executar o projeto, mantenha o arquivo CSV nesse caminho ou ajuste
o caminho utilizado pela função de carregamento dos dados.

## 2. Instalação e execução

### Pré-requisitos

-   Python 3.10 ou superior (recomendado).
-   Uma chave de API do [OpenRouter](https://openrouter.ai/).

### Clonar o projeto

``` bash
git clone <URL_DO_REPOSITORIO>
cd <PASTA_DO_PROJETO>
```

### Instalação de bibliotecas
python -m pip install pandas
python -m pip install streamlit
python -m pip install plotly.express
python -m pip install logging
python -m pip install dotenv


### Criar e ativar um ambiente virtual

Windows:

``` bash
python -m venv .venv
.venv\Scripts\activate
```

Linux ou macOS:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### Configurar as variáveis de ambiente

Crie um arquivo chamado `.env` na raiz do projeto, no mesmo nível de
`app.py`:

``` env
OPENROUTER_API_KEY=sua_chave_do_openrouter
OPENROUTER_MODEL=openai/gpt-4o-mini
```

Substitua `sua_chave_do_openrouter` pela chave gerada em sua conta
OpenRouter. Não compartilhe essa chave nem a publique no GitHub.

A aplicação deve carregar as variáveis com `python-dotenv`. Exemplo:

``` python
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")
model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
```

Inclua o arquivo `.env` no `.gitignore`:

``` gitignore
.env
.venv/
__pycache__/
```

### Executar a aplicação

Com o ambiente virtual ativo e as dependências instaladas, execute:

1.  python preprocess.py
    Essa ferramenta executa o pipeline da Análise de dados - ETL:
        1.1 - Extração: Carrega os dados do arquivo CSV de vendas
        1.2 - Transformação: Exclui dados duplicados, cria novas 
            colunas para análise de dados e limpa dados defeituosos
        1.3 - Carregamento: Salva as informações tratados na pasta
            data_processed/sales_clean.csv 

2.  streamlit run main.py


O Streamlit exibirá no terminal o endereço local da aplicação. Abra esse
endereço no navegador.

## 3. Ferramentas que o modelo pode chamar

Na integração com o OpenRouter, o modelo pode selecionar ferramentas
(tools) para consultar indicadores específicos. As ferramentas são
executadas pela aplicação, que retorna o resultado ao modelo para compor
a resposta ao usuário.

  -----------------------------------------------------------------------
  Ferramenta                          Finalidade
  ----------------------------------- -----------------------------------
  `sales_summary`                     Retorna um resumo consolidado das
                                      vendas e dos principais indicadores
                                      disponíveis.

  `monthly_revenue`                   Consulta a receita mensal
                                      considerando os pedidos concluídos.

  `cancellation_rate`                 Calcula ou consulta o percentual de
                                      pedidos cancelados.
  -----------------------------------------------------------------------

O fluxo geral é:

1.  O usuário envia uma pergunta pelo chat.
2.  A aplicação encaminha a pergunta e o contexto de dados ao modelo
    configurado.
3.  O modelo decide se precisa chamar uma das ferramentas disponíveis.
4.  A aplicação executa a ferramenta correspondente por meio da função
    responsável, como `execute_tool`.
5.  O resultado é devolvido ao modelo, que prepara uma resposta em
    linguagem natural para o usuário.

As ferramentas devem ser descritas no código enviado à API e possuir
implementações correspondentes na aplicação. Os nomes e parâmetros
definidos nas descrições precisam corresponder aos aceitos pelo
executor.

## 4. Melhoria escolhida

A melhoria escolhida foi adicionar ao dashboard um gráfico de **Top 5
cidades que mais vendem**.

O gráfico agrupa os registros pela cidade, calcula a receita de cada
uma, ordena os resultados em ordem decrescente e exibe as cinco
primeiras.

A melhoria também considera o DataFrame filtrado (`filtered_df`). Assim,
quando o usuário seleciona uma categoria ou aplica outro filtro
disponível, o ranking das cidades é atualizado de acordo com os dados
selecionados.

Essa visualização complementa o gráfico de receita mensal e facilita
identificar as cidades com maior participação nas vendas.

## 5. Estrutura básica do projeto

``` text
DataPilot/
├── app.py
├── llm.py
├── llm.py
├── main.py
├── metrics.py
├── .env
├── .gitignore
└── data_processed/
    └── sales_clean.csv
```

A estrutura acima representa os principais arquivos e diretórios
mencionados neste README. Outros módulos e arquivos podem existir no
projeto.

## 6. Segurança e observações

-   Nunca versione o arquivo `.env` nem exponha sua chave do OpenRouter.
-   Verifique se `data_processed/sales_clean.csv` existe antes de
    iniciar a aplicação.
-   Confira os nomes reais das colunas do CSV antes de alterar cálculos
    ou gráficos.
-   Mantenha as descrições das ferramentas alinhadas com suas funções e
    parâmetros reais.
