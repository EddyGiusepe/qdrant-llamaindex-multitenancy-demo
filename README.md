<h1 align="center"><font color="red">qdrant-llamaindex-multitenancy-demo</font></h1>

<font color="pink">Senior Data Scientist.: Dr. Eddy Giusepe Chirinos Isidro</font>

Demo de multitenancy com Qdrant e LlamaIndex para busca vetorial escalavel, com isolamento de dados por cliente em uma arquitetura compartilhada.

Este projeto foi baseado no artigo [Scaling Search for Multiple Customers with Qdrant's Multitenancy and LlamaIndex](https://towardsdev.com/scaling-search-for-multiple-customers-with-qdrants-multitenancy-and-llamaindex-1940929161fa), de `M K Pavan Kumar`.

![Arquitetura do projeto](https://miro.medium.com/v2/resize:fit:4800/format:webp/1*FBkC6hk4PPFvVETuhpxCIw.png)

## <font color="gree">Objetivo</font>

O objetivo e demonstrar é implementar um `pipeline RAG multitenant` usando:

- uma unica `collection` no Qdrant Cluster (no meu case usei Cluster): `sec10k_multitenant_demo`;
- quatro `tenants`: `honeywell`, `ge`, `3m` e `rtx`;
- isolamento por `tenant_id` e custom sharding;
- busca hibrida com `vetores densos` e `sparse/BM25`;
- embeddings locais via `Ollama` com `embeddinggemma:latest`;
- geracao de respostas via `Ollama` com `gemma3:latest`;
- documentos SEC 10-K como fonte de conhecimento.

Neste projeto, o Qdrant usado e o Qdrant Cluster. Portanto, nao e necessario rodar um container local do Qdrant para o fluxo principal.

## <font color="gree">Arquivos Principais</font>

`config.py` concentra as configuracoes do projeto: conexao com Qdrant, modelos Ollama, nome da collection, tenants, sharding, indices de payload, tamanho dos chunks e URLs dos filings SEC 10-K.

`step1_qdrant_config.py` cria ou conecta na collection `sec10k_multitenant_demo`. Ele tambem valida se `embeddinggemma:latest` gera embeddings com dimensao `768`, como definido em `config.py`.

`step2_knowledge_ingestion.py` baixa os filings SEC 10-K, converte HTML para texto, divide em chunks, gera embeddings com Ollama e grava os vetores no Qdrant usando o shard do tenant correto.

`step4_gold_dataset_generation.py` le os chunks ja ingeridos no Qdrant e gera um dataset de avaliacao em `sec10k_qa_dataset.jsonl`, com pares de pergunta e resposta baseados no contexto recuperado.

`step3_full_rag.py` executa o RAG interativo. Ele pede o tenant, um ano fiscal opcional e a pergunta; depois executa busca hibrida no shard correto e gera a resposta com `gemma3:latest`.

## Pre-requisitos

Instale as dependencias Python com `uv`:

```bash
uv sync
```

Tenha um Qdrant Cluster criado e acessivel. No Qdrant Cloud, copie:

- a URL HTTPS do cluster;
- a API key do cluster.

Tenha o Ollama instalado e acessivel localmente em `http://localhost:11434`.

Baixe os modelos usados pelo projeto:

```bash
ollama pull embeddinggemma:latest
ollama pull gemma3:latest
ollama list
```

## Variaveis de Ambiente

Crie ou ajuste o arquivo `.env` na raiz do projeto. Use valores reais no seu ambiente, mas nao versionar segredos.

```env
QDRANT_URL=https://SEU_CLUSTER.qdrant.io
QDRANT_API_KEY=SUA_API_KEY_DO_QDRANT
OLLAMA_BASE_URL=http://localhost:11434
HF_TOKEN=SEU_TOKEN_HUGGING_FACE
```

Observacoes:

- `QDRANT_URL` deve usar `https://` quando estiver apontando para Qdrant Cluster.
- `QDRANT_API_KEY` e necessaria para acessar o Qdrant Cluster.
- `OLLAMA_BASE_URL` deve apontar para o servidor Ollama local.
- `HF_TOKEN` e obrigatorio porque `config.py` le essa variavel com `os.environ`.

## Terminais Necessarios

Para executar o projeto com Qdrant Cluster, mantenha estes processos disponiveis:

Terminal 1: Ollama rodando localmente.

```bash
ollama serve
```

Em algumas instalacoes Linux, o Ollama ja roda como servico. Nesse caso, teste com:

```bash
curl http://localhost:11434/api/tags
```

Terminal 2: comandos do projeto.

```bash
uv run step1_qdrant_config.py
uv run step2_knowledge_ingestion.py
uv run step4_gold_dataset_generation.py
uv run step3_full_rag.py
```

Nao precisa manter um terminal com `docker run qdrant/qdrant` se estiver usando Qdrant Cluster.

## Ordem Correta de Execucao

Execute os passos nesta ordem.

1. Instalar dependencias:

```bash
uv sync
```

2. Confirmar que o Ollama esta respondendo:

```bash
curl http://localhost:11434/api/tags
```

3. Baixar os modelos:

```bash
ollama pull embeddinggemma:latest
ollama pull gemma3:latest
```

4. Criar/configurar a collection no Qdrant:

```bash
uv run step1_qdrant_config.py
```

Resultado esperado: a collection `sec10k_multitenant_demo` fica pronta no Qdrant, com vetores densos, sparse vectors, custom sharding e payload indexes.

5. Ingerir os documentos SEC 10-K:

```bash
uv run step2_knowledge_ingestion.py
```

Este passo baixa os documentos, cria chunks, gera embeddings e grava tudo no Qdrant. Ele deve ser executado antes dos passos de RAG e de geracao do dataset.

6. Gerar o dataset de avaliacao:

```bash
uv run step4_gold_dataset_generation.py
```

Este passo cria o arquivo:

```text
sec10k_qa_dataset.jsonl
```

Ele depende dos chunks ja existentes no Qdrant. Se o `step2` nao foi executado com sucesso, o `step4` nao tera dados para amostrar.

7. Executar o RAG interativo:

```bash
uv run step3_full_rag.py
```

O script solicita:

- tenant: `honeywell`, `ge`, `3m` ou `rtx`;
- fiscal year opcional: `2023`, `2024`, `2025` ou vazio para todos;
- query do usuario.

Exemplo de uso:

```text
Tenant (honeywell, ge, 3m, rtx): honeywell
Fiscal year (2023 / 2024 / 2025, blank = all years): 2024
Query: What are Honeywell's supply chain risks?
```

## Configuracao Criada no Qdrant

A configuracao esperada pelo projeto e:

- collection: `sec10k_multitenant_demo`;
- dense vector name: `dense`;
- dense vector size: `768`;
- dense distance: `Cosine`;
- sparse vector name: `sparse`;
- sparse model: `Qdrant/bm25`;
- sharding method: custom;
- tenants/shard keys: `honeywell`, `ge`, `3m`, `rtx`;
- shards por tenant: `2`;
- total de shards: `8`;
- replication factor: `2`;
- payload indexes:
  - `tenant_id` como `keyword`;
  - `fiscal_year` como `integer`.

## Troubleshooting

Erro:

```text
Failed to connect to Ollama
```

Significa que o servidor Ollama nao esta rodando ou nao esta acessivel em `OLLAMA_BASE_URL`. Inicie com:

```bash
ollama serve
```

Depois teste:

```bash
curl http://localhost:11434/api/tags
```

Erro:

```text
Collection `sec10k_multitenant_demo` doesn't exist
```

Significa que o `step1_qdrant_config.py` ainda nao criou a collection, ou que `QDRANT_URL` esta apontando para outro cluster. Rode:

```bash
uv run step1_qdrant_config.py
```

Erro:

```text
Connection refused
```

Quando acontece com Qdrant, geralmente significa que `QDRANT_URL` esta apontando para um endpoint local, como `http://localhost:6333`, mas nao existe Qdrant rodando nessa porta. Se estiver usando Qdrant Cluster, confirme que `QDRANT_URL` usa a URL HTTPS do cluster.

Aviso:

```text
Api key is used with an insecure connection
```

Esse aviso aparece quando uma API key e usada com URL `http://`. Para Qdrant Cluster, use `https://`. Para Qdrant local sem seguranca, deixe `QDRANT_API_KEY` vazia.

Erro ao baixar filings SEC:

```text
403 Forbidden
```

O SEC EDGAR exige um `User-Agent` descritivo. Ajuste `SEC_USER_AGENT` em `config.py` com seu nome e e-mail.
