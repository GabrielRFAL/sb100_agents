# Architecture

## Public Contracts

`core/schemas.py` is the source of truth for public request and response contracts.
FastAPI routes import API schemas from this module instead of declaring local
Pydantic models. Shared cross-layer message and token contracts also live there:

- `UserCreate`, `RegisterResponse`, `Token`
- `UserProfile`, `ChatRequest`, `ChatResponse`
- `ChatMessage`, `ConversationRole`, `ChatRole`, `AccessTokenClaims`

## Request Flow

`api/routes/auth.py` receives authentication requests and delegates persistence to
`database.db` and `database.models`. It returns only `core.schemas` response
models.

`api/routes/chat.py` receives `ChatRequest`, authenticates via
`api.dependencies.verify_token`, stores session history in
`memory.conversation.ConversationBuffer`, retrieves context through
`retrieval.embedder` and `retrieval.vector_store`, and returns `ChatResponse`.

## Integration Boundaries

The memory, generation and verification layers exchange conversation history as
`ChatMessage`. The generation layer accepts `UserProfile` and returns generated
answer text. The verification gate wraps generation output as `ChatResponse`.

JWT creation accepts `AccessTokenClaims`; token decoding is treated as untrusted
external data and narrowed to `Mapping[str, object]` before individual claims are
read.
