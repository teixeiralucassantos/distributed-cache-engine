# Distributed Cache Engine

Motor de cache em memória com políticas de evicão **LRU** e **LFU**,
ambas com operações **O(1)** de verdade (não um `sorted()` disfarçado),
**TTL** por chave e métricas de observabilidade (hit rate, evicões) —
exposto como serviço HTTP, simulando um cache remoto estilo Redis/
Memcached, implementado do zero.

## Problema resolvido

"Implementar um LRU cache O(1)" é um dos exercícios mais citados de
entrevista de engenharia de backend — e também a base de qualquer
camada de cache de produção. Este projeto implementa as duas políticas
de evicção mais usadas corretamente (não com atalhos que parecem certos
mas são O(n)), mais a parte que o exercício de entrevista geralmente
não cobre: TTL e métricas.

## Funcionalidades

- **LRU O(1)** (`lru_cache.py`): lista duplamente ligada + dicionário —
  `get`/`put` sem nenhuma varredura linear.
- **LFU O(1)** (`lfu_cache.py`): baldes de frequência (frequency
  buckets), com desempate por LRU dentro da mesma frequência — o
  algoritmo clássico que evita precisar reordenar uma fila de
  prioridade a cada acesso.
- **TTL com relógio injetável** (`ttl.py`): expiração por tempo de vida,
  testável sem depender de `time.sleep` real.
- **Métricas** (`stats.py`): hits, misses, evictions, taxa de acerto.
- **Store unificada** (`cache_store.py`): combina política de evicção +
  TTL + métricas numa única interface `set`/`get`.
- **API REST** (`api.py`): cache exposto via HTTP, como um serviço de
  cache remoto.

## Arquitetura

```
src/cache_engine/
├── lru_cache.py       # LRU O(1) via lista duplamente ligada
├── lfu_cache.py          # LFU O(1) via baldes de frequencia
├── ttl.py                   # expiracao por tempo de vida
├── stats.py                    # metricas de observabilidade
├── cache_store.py                 # une politica + TTL + metricas
└── api.py                            # API REST (FastAPI)
```

## Pré-requisitos

- Python 3.11+
- (opcional) Docker e Docker Compose

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
uvicorn cache_engine.api:app --app-dir src --reload --port 8006
```

Ou com Docker: `docker compose up --build`.

## Exemplo de uso

```bash
curl -X PUT http://localhost:8006/cache/usuario-1 -H "Content-Type: application/json" -d '{"value": {"nome": "Maria"}, "ttl_seconds": 60}'
curl http://localhost:8006/cache/usuario-1
curl http://localhost:8006/stats
```

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| PUT | `/cache/{key}` | Grava uma chave, com TTL opcional |
| GET | `/cache/{key}` | Le uma chave (404 se ausente ou expirada) |
| GET | `/stats` | Hits, misses, evictions, taxa de acerto |
| GET | `/health` | Verificação de disponibilidade |

## Testes

```bash
pytest
```

Os testes verificam o comportamento de evicção com precisão: no LRU,
qual chave é removida depois de um `get` que atualiza a recência; no
LFU, o desempate por LRU entre chaves de mesma frequência; TTL com
relógio falso controlando exatamente quando uma entrada expira; e a
store unificada combinando os três comportamentos.

## Limitações conhecidas

- Em memória e de processo único — "distribuído" no nome descreve o
  caso de uso-alvo (cache remoto acessado via HTTP por múltiplos
  clientes), não replicação entre múltiplos nós do próprio cache.
- Sem persistência em disco: reiniciar o processo limpa o cache.

## Licença

MIT — ver [LICENSE](LICENSE).
