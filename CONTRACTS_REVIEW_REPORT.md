# Revisao de contratos publicos e tipagem

## Resumo

Foi feita uma revisao das assinaturas, tipos de retorno e schemas Pydantic usados
entre as camadas do SB100. O objetivo principal foi consolidar `core/schemas.py`
como fonte unica dos contratos publicos, remover tipos implicitos nas fronteiras
entre modulos e garantir que `mypy --strict` passe nos pontos de integracao.

## O que foi alterado

- `core/schemas.py` passou a concentrar os schemas publicos de auth e chat:
  `UserCreate`, `RegisterResponse`, `Token`, `UserProfile`, `ChatRequest` e
  `ChatResponse`.
- `core/schemas.py` tambem passou a declarar contratos compartilhados entre
  camadas: `ChatMessage`, `ChatRole`, `ConversationRole` e `AccessTokenClaims`.
- `api/routes/auth.py` deixou de declarar modelos Pydantic locais e passou a
  importar todos os schemas publicos de `core/schemas.py`.
- `memory/conversation.py`, `generation/llm.py` e `verification/gate.py` passaram
  a trocar historico usando `ChatMessage`, evitando `list[dict[str, str]]` como
  contrato implicito.
- `api/dependencies.py` e `api/routes/chat.py` passaram a tratar payloads JWT
  decodificados como dados externos estreitados para `Mapping[str, object]`.
- `verification/entropy.py`, `database/db.py` e `database/semantic_chunker.py`
  foram ajustados para evitar `Any` em pontos tipados.
- `ARCHITECTURE.md` foi criado para documentar a arquitetura real e os contratos
  efetivamente usados.
- `pyproject.toml` foi atualizado com os targets de mypy, permitindo executar o
  comando literal `python -m mypy --strict`.

## Criterios de avaliacao

### 1. Nenhuma funcao publica com parametro ou retorno tipado como `Any`

Atendido.

Foi feita uma varredura nos pacotes principais (`api`, `core`, `retrieval`,
`generation`, `memory`, `verification`, `database`, `ui`) e nao restaram
ocorrencias de `Any` em assinaturas publicas.

Evidencias principais:

- `api/routes/auth.py`: `create_access_token` agora recebe `AccessTokenClaims`.
- `memory/conversation.py`: `add` recebe `ConversationRole` e `to_messages`
  retorna `list[ChatMessage]`.
- `generation/llm.py`: `generate` recebe `list[ChatMessage]`.
- `verification/gate.py`: `evaluate` recebe `list[ChatMessage]`.
- `database/db.py`: listener DB-API usa `Protocol` em vez de `Any`.

### 2. Todos os schemas de request/response da API derivam exclusivamente de `core/schemas.py`

Atendido.

Antes, `api/routes/auth.py` declarava localmente `UserCreate` e `Token`. Esses
schemas foram movidos para `core/schemas.py`, junto com `RegisterResponse`.

Agora as rotas usam apenas schemas importados de `core/schemas.py`:

- `POST /auth/register`: `UserCreate` como request e `RegisterResponse` como
  response.
- `POST /auth/token`: `Token` como response.
- `POST /chat`: `ChatRequest` como request e `ChatResponse` como response.

### 3. Interfaces entre modulos documentadas em codigo real e `ARCHITECTURE.md` condizem com o real

Atendido.

Foi criado `ARCHITECTURE.md` documentando:

- `core/schemas.py` como fonte unica dos contratos publicos.
- Fluxo real de auth: `api/routes/auth.py` -> `database.db` /
  `database.models`.
- Fluxo real de chat: `api/routes/chat.py` -> `api.dependencies` ->
  `memory.conversation` -> `retrieval` -> `generation` -> `verification`.
- Contrato compartilhado `ChatMessage` entre memoria, geracao e verificacao.
- Tratamento de JWT como dado externo estreitado antes do consumo.

Essa documentacao foi escrita com base nas importacoes e chamadas reais do
codigo apos a alteracao.

### 4. `mypy --strict` sem erros de tipo nos pontos de integracao entre modulos

Atendido.

O `pyproject.toml` agora define os pacotes principais como alvo de mypy:

- `api`
- `core`
- `retrieval`
- `generation`
- `memory`
- `verification`

Com isso, o comando literal passa:

```bash
python -m mypy --strict
```

Resultado validado:

```text
Success: no issues found in 22 source files
```

## Validacao executada

Foram executados:

```bash
python -m mypy --strict
python -m pytest
```

Resultados:

```text
mypy: Success: no issues found in 22 source files
pytest: 267 passed, 1 warning
```

## Conclusao

Os contratos publicos da API estao centralizados em `core/schemas.py`, as
fronteiras entre camadas usam tipos explicitos compartilhados, a arquitetura foi
documentada em `ARCHITECTURE.md` e a validacao com `mypy --strict` e a suite de
testes confirma que os criterios de aceite foram atendidos.
