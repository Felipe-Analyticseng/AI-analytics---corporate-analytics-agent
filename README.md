# Corporate Analytics Agent — Documentação Completa

Projeto de portfólio em **IA aplicada a Analytics**, utilizando **Streamlit**, **PostgreSQL**, **RAG**, **HyDE**, **FAISS**, **LangChain** e **LLM local via Ollama**.

A proposta é demonstrar como uma camada analítica confiável, construída a partir de tabelas Gold, pode ser consumida por um agente corporativo capaz de responder perguntas executivas em linguagem natural, com rastreabilidade técnica e controle sobre as consultas SQL executadas.

Este documento consolida em um único material:

- README principal do projeto;
- arquitetura da solução;
- estratégia RAG;
- funcionamento do HyDE;
- SQL controlado;
- observabilidade técnica;
- benchmark de recuperação;
- setup local;
- troubleshooting;
- possibilidades de evolução.

---

# 1. README Principal

## Visão Geral

Este projeto implementa um agente analítico corporativo que combina dados estruturados em PostgreSQL, consultas SQL controladas, recuperação de contexto com RAG, estratégia HyDE e geração de resposta executiva com LLM.

O agente foi desenvolvido para consumir as tabelas Gold geradas por um pipeline PySpark com Arquitetura Medalhão.

Fluxo geral:

```text
Dados estruturados no PostgreSQL
  ↓
Consulta SQL controlada
  ↓
RAG + HyDE para contexto metodológico
  ↓
LLM para resposta executiva
  ↓
Interface Streamlit
```

---

## Objetivo do Projeto

O objetivo é demonstrar uma arquitetura de IA aplicada a Analytics, conectando dados estruturados com técnicas de recuperação de contexto.

O projeto cobre:

- consulta a dados analíticos no PostgreSQL;
- roteamento de perguntas por intenção;
- execução de SQL controlado;
- uso de RAG para contexto metodológico;
- uso de HyDE para melhorar a recuperação semântica;
- geração de resposta executiva com LLM;
- observabilidade técnica da recuperação;
- benchmark de estratégias RAG;
- interface de chat em Streamlit.

---

## Arquitetura Geral

```text
Usuário
  ↓
Streamlit Chat
  ↓
Agent Engine
  ↓
Query Router
  ↓
SQL controlado no PostgreSQL
  ↓
RAG Engine
  ↓
HyDE Engine
  ↓
LLM
  ↓
Resposta executiva
```

---

## Integração com o Pipeline PySpark

Este agente foi desenvolvido para consumir dados tratados por um pipeline de Engenharia de Dados com PySpark.

Fluxo integrado:

```text
PySpark Lakehouse Pipeline
  ↓
Bronze / Silver / Gold
  ↓
PostgreSQL Serving Layer
  ↓
Corporate Analytics Agent
```

As tabelas consumidas pelo agente são:

```text
gold_sales_by_state
gold_sales_by_category
gold_monthly_revenue
gold_customer_revenue
```

Essas tabelas representam a camada Gold do pipeline, ou seja, dados já tratados, agregados e prontos para consumo analítico.

---

## Separação de Responsabilidades

Uma decisão importante do projeto é separar claramente o papel de cada componente:

| Componente | Responsabilidade |
|---|---|
| PostgreSQL | Fonte da verdade quantitativa |
| SQL Controlado | Consulta segura aos dados Gold |
| RAG | Contexto metodológico e regras de negócio |
| HyDE | Melhoria da recuperação semântica |
| LLM | Geração da resposta executiva |
| Streamlit | Interface de interação com o usuário |

Essa separação evita que o LLM invente números ou gere consultas inseguras.

---

# 2. Como o Agente Funciona

O fluxo de execução é:

1. O usuário faz uma pergunta em linguagem natural.
2. O `query_router` identifica a intenção da pergunta.
3. O agente seleciona uma consulta SQL previamente controlada.
4. A consulta é executada no PostgreSQL.
5. O RAG recupera documentos de contexto em `rag_docs`.
6. Se HyDE estiver ativo, o agente gera um documento hipotético para melhorar a busca.
7. O LLM recebe:
   - a pergunta original;
   - o resultado SQL;
   - o contexto RAG;
   - as regras metodológicas.
8. O agente retorna uma resposta executiva em português.

---

## Exemplo de Fluxo

Pergunta do usuário:

```text
Qual estado teve maior receita?
```

O agente executa:

```text
1. Identifica intenção: sales_by_state
2. Executa SQL na tabela gold_sales_by_state
3. Recupera documentos sobre métricas, regras de negócio e interpretação
4. Gera resposta executiva baseada no SQL e no contexto
```

---

# 3. SQL Controlado

O agente **não gera SQL livremente**.

Em vez disso, utiliza um roteador de perguntas que mapeia intenções de negócio para consultas SQL previamente definidas.

Exemplos de intenções:

```text
sales_by_state
sales_by_category
monthly_revenue
customer_revenue
executive_summary
```

Essa decisão reduz riscos como:

- alucinação de SQL;
- consulta a tabelas inexistentes;
- exposição indevida de dados;
- erros de sintaxe gerados pelo LLM;
- respostas baseadas em métricas não confiáveis.

A abordagem torna o agente mais seguro e adequado para um cenário corporativo.

---

## Por que essa decisão é importante?

Em projetos de IA conectados a dados corporativos, permitir que o LLM gere SQL livremente pode ser arriscado.

Problemas possíveis:

- consulta em tabelas erradas;
- criação de métricas inexistentes;
- exposição de colunas sensíveis;
- alto custo computacional;
- dificuldade de auditoria;
- respostas inconsistentes.

Neste projeto, o LLM não decide a query. Ele interpreta a resposta final a partir de dados já consultados de forma controlada.

---

# 4. Estratégia RAG

## Papel do RAG no Projeto

Neste projeto, o RAG **não é usado para buscar os números finais**.

Os números vêm do PostgreSQL.

O RAG é usado para recuperar contexto sobre:

- definição das métricas;
- regras de negócio;
- arquitetura medalhão;
- interpretação de KPIs;
- limitações dos dados;
- glossário executivo;
- metodologia de análise.

A separação é:

```text
SQL = fonte da verdade quantitativa
RAG = contexto metodológico
LLM = geração da resposta executiva
```

---

## Baseline Semântico

Na estratégia baseline, o agente usa diretamente a pergunta original do usuário para buscar documentos relevantes no índice vetorial.

Exemplo:

```text
Qual estado teve maior receita?
```

Essa pergunta é enviada diretamente ao mecanismo de busca semântica.

Vantagem:

- simples;
- rápida;
- fácil de interpretar;
- adequada para perguntas claras e bem contextualizadas.

Limitação:

- perguntas curtas podem não conter contexto suficiente para recuperar os melhores documentos.

---

# 5. Estratégia HyDE

HyDE significa **Hypothetical Document Embeddings**.

Nesta estratégia, o agente primeiro gera um documento hipotético, em português, descrevendo que tipo de conteúdo seria útil para responder à pergunta.

Depois, esse documento hipotético é usado como consulta semântica no RAG.

Fluxo:

```text
Pergunta do usuário
  ↓
Documento hipotético gerado pelo LLM
  ↓
Busca semântica no FAISS
  ↓
Chunks mais relevantes
  ↓
Resposta final com dados reais + contexto
```

---

## Por que usar HyDE?

Perguntas curtas nem sempre trazem termos suficientes para uma recuperação semântica precisa.

Exemplo:

```text
Qual estado teve maior receita?
```

Essa pergunta pode ser enriquecida semanticamente pelo HyDE com termos como:

```text
camada Gold
gold_sales_by_state
total_revenue
receita por estado
métrica de receita
regras de negócio
pedidos concluídos
interpretação executiva
```

Isso aumenta a chance de recuperar documentos metodológicos mais relevantes.

---

## Diferença entre Baseline e HyDE

| Estratégia | Como funciona | Melhor uso |
|---|---|---|
| Baseline Semântico | Usa a pergunta original | Perguntas claras e completas |
| HyDE | Gera documento hipotético antes da busca | Perguntas curtas ou pouco contextualizadas |

---

# 6. Observabilidade Técnica

A interface mostra detalhes técnicos da execução para facilitar validação e explicação do comportamento do agente.

São exibidos:

- intenção identificada;
- estratégia RAG utilizada;
- comparação da recuperação;
- score médio de recuperação;
- coleção vetorial utilizada;
- diagnóstico dos chunks recuperados;
- fontes recuperadas;
- consulta usada na recuperação semântica;
- SQL executado;
- documento hipotético gerado pelo HyDE;
- contexto RAG utilizado.

Essa camada de observabilidade ajuda a responder perguntas como:

```text
O agente usou os documentos corretos?
A resposta está apoiada em dados reais?
A estratégia HyDE melhorou a recuperação?
Qual SQL foi executado?
Quais fontes foram usadas?
```

---

## Diagnóstico de Recuperação

O agente exibe uma tabela técnica de diagnóstico dos chunks recuperados.

Exemplo:

```text
====================================================================================================
DIAGNÓSTICO DOS CHUNKS RECUPERADOS
====================================================================================================

| Ranking | Fonte                    | Chunk | Score Bruto | Score Normalizado |
|--------:|--------------------------|------:|------------:|------------------:|
| 1       | 01_definicao_metricas.md | 0     | 0.4321      | 0.6981            |
| 2       | 02_regras_negocio.md     | 1     | 0.4678      | 0.6814            |
```

O score normalizado indica proximidade semântica entre a consulta e o chunk recuperado.

Quanto maior o score normalizado, maior a proximidade semântica.

---

## Como interpretar o Score

O score exibido é uma métrica diagnóstica calculada a partir da distância retornada pelo FAISS.

Interpretação prática:

```text
Score mais alto = maior proximidade semântica
Score mais baixo = menor proximidade semântica
```

Essa métrica não deve ser interpretada como uma avaliação absoluta da qualidade do modelo, mas sim como um indicador útil para comparar execuções, estratégias e configurações de chunking.

---

# 7. Benchmark de Estratégias

O projeto inclui um módulo de avaliação para comparar estratégias de recuperação.

Arquivo:

```text
evaluation/rag_experiments.py
```

Para executar:

```bash
python -m evaluation.rag_experiments
```

O benchmark compara diferentes combinações de:

- estratégia RAG;
- uso ou não de HyDE;
- tamanho de chunk;
- overlap;
- fontes esperadas;
- fontes recuperadas;
- taxa de acerto.

Exemplo de saída:

```text
====================================================================================================
COMPARAÇÃO DAS ESTRATÉGIAS DE RECUPERAÇÃO
====================================================================================================

| Experimento                 | Estratégia | Coleção           | Threshold | Count | HyDE  | Score | Taxa de Acerto |
|----------------------------|------------|-------------------|----------:|------:|-------|------:|----------------|
| hyde_recursive_900_150     | hyde       | recursive_900_150 | 0.70      | 5     | True  | 0.68  | 3/5            |
| semantic_recursive_900_150 | padrão     | recursive_900_150 | 0.70      | 5     | False | 0.61  | 2/5            |
```

A taxa de acerto é calculada comparando as fontes recuperadas com as fontes esperadas no arquivo:

```text
evaluation/questions.yaml
```

---

## Diferença entre Score e Taxa de Acerto

| Métrica | O que mede |
|---|---|
| Score | Proximidade semântica média dos chunks recuperados |
| Taxa de Acerto | Quantidade de fontes esperadas que foram recuperadas |
| Intenção correta | Se o roteador classificou corretamente a pergunta |

A taxa de acerto só faz sentido no benchmark, porque depende de perguntas com gabarito.

Em uma pergunta isolada no chat, a taxa de acerto pode aparecer como `N/A`.

---

# 8. Estrutura do Projeto

```text
.
├── app_streamlit.py
│
├── ai/
│   ├── hyde_engine.py
│   ├── llm_client.py
│   └── rag_engine.py
│
├── core/
│   ├── agent_engine.py
│   ├── database.py
│   └── query_router.py
│
├── evaluation/
│   ├── questions.yaml
│   └── rag_experiments.py
│
├── rag_docs/
│   ├── 01_definicao_metricas.md
│   ├── 02_regras_negocio.md
│   ├── 03_glossario_executivo.md
│   ├── 04_arquitetura_medalhao.md
│   ├── 05_guia_interpretacao_kpis.md
│   └── 06_limitacoes_dados.md
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

# 9. Principais Arquivos

## `app_streamlit.py`

Interface do agente.

Responsável por:

- renderizar o chat;
- permitir escolha da estratégia RAG;
- exibir resposta executiva;
- mostrar dados consultados;
- mostrar detalhes técnicos da execução.

---

## `core/agent_engine.py`

Motor principal do agente.

Responsável por orquestrar:

- roteamento da pergunta;
- execução SQL;
- recuperação RAG;
- chamada ao LLM;
- montagem da resposta final.

---

## `core/query_router.py`

Roteador de intenções.

Mapeia perguntas do usuário para consultas SQL controladas.

Exemplo:

```text
Pergunta: Qual estado teve maior receita?
Intenção: sales_by_state
Tabela: gold_sales_by_state
```

---

## `core/database.py`

Camada de conexão com PostgreSQL.

Utiliza SQLAlchemy e variável de ambiente `DATABASE_URL`.

---

## `ai/rag_engine.py`

Motor de RAG.

Responsável por:

- carregar documentos Markdown;
- quebrar documentos em chunks;
- criar índice vetorial com FAISS;
- buscar chunks relevantes;
- retornar fontes e diagnóstico.

---

## `ai/hyde_engine.py`

Motor HyDE.

Responsável por gerar um documento hipotético que melhora a recuperação semântica.

---

## `ai/llm_client.py`

Camada de integração com o LLM local via Ollama.

Responsável por:

- carregar modelo LLM;
- carregar modelo de embeddings;
- gerar a resposta executiva final.

---

# 10. Tecnologias Utilizadas

| Tecnologia | Uso no projeto |
|---|---|
| Python | Linguagem principal |
| Streamlit | Interface de chat |
| PostgreSQL | Fonte de dados analíticos |
| SQLAlchemy | Conexão com o banco |
| Pandas | Manipulação dos resultados SQL |
| LangChain | Orquestração LLM/RAG |
| FAISS | Índice vetorial |
| Ollama | Execução local do LLM |
| RAG | Recuperação de contexto |
| HyDE | Expansão semântica da pergunta |
| PyYAML | Configuração dos testes |
| Tabulate | Exibição de tabelas de benchmark |

---

# 11. Pré-requisitos

Para rodar localmente:

```text
Python 3.10+
PostgreSQL rodando
Tabelas Gold carregadas no banco
Ollama instalado
Modelos Ollama baixados
```

Modelos usados:

```text
llama3.2:3b
nomic-embed-text:latest
```

---

# 12. Como Executar Localmente

## 1. Clonar o repositório

```bash
git clone https://github.com/Felipe-Analyticseng/corporate-analytics-agent.git
cd corporate-analytics-agent
```

## 2. Criar ambiente virtual

```bash
python -m venv venv
```

Ativar no Git Bash:

```bash
source venv/Scripts/activate
```

Ativar no Windows CMD:

```cmd
venv\Scripts\activate
```

## 3. Instalar dependências

```bash
pip install -r requirements.txt
```

## 4. Configurar variáveis de ambiente

Crie um arquivo `.env` com base no `.env.example`.

Exemplo:

```env
DATABASE_URL=postgresql+psycopg2://postgres:admin@localhost:5432/postgres

OLLAMA_MODEL=llama3.2:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text:latest

RAG_DOCS_PATH=rag_docs
```

## 5. Baixar modelos no Ollama

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text:latest
```

Validar modelo principal:

```bash
ollama run llama3.2:3b "Responda apenas: ok"
```

## 6. Testar o Ollama pelo Python

```bash
python test_ollama.py
```

## 7. Testar o agente pelo terminal

```bash
python test_agent.py
```

## 8. Rodar a interface Streamlit

```bash
streamlit run app_streamlit.py
```

A aplicação será aberta no navegador local.

---

# 13. Perguntas de Teste

Exemplos de perguntas suportadas:

```text
Qual estado teve maior receita?
Qual categoria teve melhor desempenho?
Como foi a evolução mensal da receita?
Quais clientes geraram mais receita?
Faça um resumo executivo da camada Gold.
```

---

# 14. Exemplos de Intenções

| Pergunta | Intenção |
|---|---|
| Qual estado teve maior receita? | sales_by_state |
| Qual categoria vendeu mais? | sales_by_category |
| Como foi a evolução mensal? | monthly_revenue |
| Quais clientes geraram mais receita? | customer_revenue |
| Faça um resumo executivo | executive_summary |

---

# 15. Limitações

A versão atual foi desenhada para execução local.

Principais limitações:

- depende de PostgreSQL local ou configurado via `DATABASE_URL`;
- depende de Ollama rodando localmente;
- não executa SQL livre gerado pelo LLM;
- o RAG usa documentos locais em Markdown;
- o índice FAISS é gerado localmente;
- a taxa de acerto só é calculada no benchmark, não em uma pergunta isolada.

---

# 16. Possíveis Evoluções

Possíveis próximos passos:

- suporte a LLM provider externo para deploy em cloud;
- publicação em Streamlit Community Cloud ou Render;
- uso de PostgreSQL cloud;
- LangGraph para orquestração multi-etapas;
- LLM as a Judge para avaliação das respostas;
- busca híbrida com BM25 + embeddings;
- autenticação de usuário;
- histórico persistente de perguntas;
- conexão com dashboards;
- suporte a múltiplos domínios de negócio;
- camada de governança para validação de respostas.

---

# 17. Decisões Técnicas

## Por que SQL controlado?

Porque em ambientes corporativos é arriscado permitir que um LLM gere consultas SQL livremente.

O SQL controlado:

- aumenta segurança;
- reduz alucinação;
- evita consultas inválidas;
- facilita auditoria;
- garante que o agente consulte apenas tabelas confiáveis.

---

## Por que RAG?

Porque o LLM precisa de contexto metodológico para explicar corretamente as métricas.

O RAG permite que o agente consulte documentos sobre:

- regras de negócio;
- definições;
- glossário;
- limitações;
- interpretação dos KPIs.

---

## Por que HyDE?

Porque perguntas curtas nem sempre carregam contexto suficiente para uma boa recuperação semântica.

O HyDE gera um documento hipotético mais rico e usa esse conteúdo para buscar documentos mais relevantes.

---

## Por que PostgreSQL?

Porque o PostgreSQL funciona como camada de serving analítica entre o pipeline PySpark e o agente.

Essa separação evita que o agente dependa diretamente dos arquivos de processamento.

---

# 18. Integração com o Projeto Data Engineering

Este agente foi pensado para consumir o projeto:

```text
Data Engineering Portfolio — PySpark Lakehouse
```

Fluxo completo:

```text
Raw Data
  ↓
PySpark Bronze/Silver/Gold
  ↓
PostgreSQL
  ↓
Corporate Analytics Agent
  ↓
Resposta executiva
```

Essa integração demonstra uma visão completa de:

- Engenharia de Dados;
- Analytics Engineering;
- camada semântica;
- IA aplicada a dados;
- consumo executivo.

---

# 19. Setup Local e Observações de Ambiente

## PostgreSQL

O banco precisa conter as tabelas Gold:

```text
gold_sales_by_state
gold_sales_by_category
gold_monthly_revenue
gold_customer_revenue
```

Essas tabelas são geradas pelo projeto PySpark Lakehouse.

---

## Ollama

Validar modelos disponíveis:

```bash
ollama list
```

Modelos recomendados:

```text
llama3.2:3b
nomic-embed-text:latest
```

Teste rápido:

```bash
ollama run llama3.2:3b "Responda apenas: ok"
```

---

## Variáveis de Ambiente

Arquivo `.env` esperado:

```env
DATABASE_URL=postgresql+psycopg2://postgres:admin@localhost:5432/postgres

OLLAMA_MODEL=llama3.2:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text:latest

RAG_DOCS_PATH=rag_docs
```

O arquivo `.env` não deve ser versionado.

O repositório deve conter apenas:

```text
.env.example
```

---

# 20. Troubleshooting

## Erro de conexão com PostgreSQL

Possíveis causas:

- PostgreSQL não está rodando;
- `DATABASE_URL` incorreta;
- banco diferente do usado pelo pipeline PySpark;
- tabelas Gold não foram carregadas.

Validação:

```sql
SELECT * FROM gold_sales_by_state;
SELECT * FROM gold_sales_by_category;
SELECT * FROM gold_monthly_revenue;
SELECT * FROM gold_customer_revenue;
```

---

## Tabela Gold não encontrada

Erro típico:

```text
relation "gold_sales_by_state" does not exist
```

Solução:

Executar o pipeline PySpark antes de rodar o agente:

```bash
python scripts/run_pipeline.py
```

Ou carregar diretamente a Gold no PostgreSQL pelo projeto PySpark:

```bash
python -m spark.jobs.load_gold_to_postgres
```

---

## Ollama retorna erro 500

Possíveis causas:

- modelo pesado demais para a máquina;
- modelo corrompido;
- Ollama não está rodando corretamente.

Solução recomendada:

```bash
ollama pull llama3.2:3b
ollama run llama3.2:3b "Responda apenas: ok"
```

No `.env`:

```env
OLLAMA_MODEL=llama3.2:3b
```

---

## Modelo de embedding não encontrado

Erro pode ocorrer se `nomic-embed-text` não estiver instalado.

Solução:

```bash
ollama pull nomic-embed-text:latest
```

---

## Erro no FAISS ou índice vetorial

Possíveis causas:

- pasta `storage/` corrompida;
- mudança no modelo de embeddings;
- mudança na estrutura dos documentos.

Solução:

- apagar a pasta `storage/`;
- rodar novamente o app;
- o índice será recriado.

A pasta `storage/` não deve ser versionada no GitHub.

---

## Erro no Streamlit

Subir novamente:

```bash
streamlit run app_streamlit.py
```

Verificar se o ambiente virtual está ativo e se as dependências foram instaladas:

```bash
pip install -r requirements.txt
```

---

# 21. Checklist Antes de Subir no GitHub

Validar que o `.gitignore` contém:

```gitignore
.env
.env.local
.env.render

venv/
.venv/
env/

__pycache__/
*.pyc
*.pyo
*.pyd

storage/
evaluation/results/

.faiss/
*.index
*.log

.DS_Store
Thumbs.db
```

Não subir:

```text
.env
venv/
storage/
evaluation/results/
tokens
chaves
índices FAISS gerados localmente
```

Subir:

```text
README.md
.env.example
app_streamlit.py
ai/
core/
evaluation/questions.yaml
evaluation/rag_experiments.py
rag_docs/
requirements.txt
.gitignore
```

---

# 22. Comandos Git

## Primeiro commit

```bash
cd ~/Desktop/Felipe/Estudos/corporate_analytics_agent

git init
git status

git add .
git commit -m "feat: add corporate analytics agent with RAG and HyDE"

git branch -M main
git remote add origin https://github.com/Felipe-Analyticseng/corporate-analytics-agent.git
git push -u origin main
```

## Se o remote já existir

```bash
git remote remove origin
git remote add origin https://github.com/Felipe-Analyticseng/corporate-analytics-agent.git
git push -u origin main
```

## Próximos commits

```bash
git status
git add .
git commit -m "docs: improve project documentation"
git push
```

---

# 23. Observação sobre Deploy

A versão local utiliza Ollama.

Para deploy público em cloud, recomenda-se trocar o provedor de LLM para uma API externa configurada por variável de ambiente, pois serviços cloud não acessam o Ollama local da máquina.

Estratégia recomendada para demonstração pública:

```text
1. Manter GitHub aberto com documentação robusta.
2. Gravar vídeo curto demonstrando o agente funcionando localmente.
3. Publicar prints da arquitetura e da observabilidade.
4. Evoluir depois para Streamlit Community Cloud ou Render usando LLM provider externo.
```

---

# 24. Status

Projeto funcional localmente.

Fluxo validado:

```text
Pergunta
  ↓
Query Router
  ↓
SQL Gold
  ↓
RAG / HyDE
  ↓
LLM
  ↓
Resposta executiva
```

---

