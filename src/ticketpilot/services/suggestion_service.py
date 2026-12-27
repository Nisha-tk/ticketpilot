# Imports: ID type, LLM client, DB session and app layers
from uuid import UUID

from openai import OpenAI, OpenAIError
from sqlalchemy.orm import Session

from ticketpilot.core.config import settings
from ticketpilot.core.constants import ErrorCode, Suggestion
from ticketpilot.core.exceptions import AppError
from ticketpilot.repositories import document_repository, ticket_repository
from ticketpilot.services import ticket_service


# Suggests a fix using resolved tickets and uploaded documents
def suggest_fix(db: Session, tenant_id: UUID, ticket_id: UUID) -> dict:
    ticket = ticket_service.get_ticket(db, tenant_id, ticket_id)  # raises 404

    # Too little detail: ask the user for more
    if len(ticket.description.split()) < Suggestion.MIN_WORDS:
        return {"suggestion": Suggestion.MORE_INFO_MESSAGE, "based_on": []}

    # Retrieval: search both sources and keep only close matches
    matches, chunks = [], []
    if ticket.embedding is not None:
        ticket_rows = ticket_repository.find_similar(
            db, ticket, Suggestion.MAX_MATCHES, resolved_only=True
        )
        matches = [t for t, d in ticket_rows if 1 - d >= Suggestion.MIN_SCORE]

        chunk_rows = document_repository.find_similar(
            db, tenant_id, ticket.embedding, Suggestion.MAX_MATCHES
        )
        chunks = [c for c, d in chunk_rows if 1 - d >= Suggestion.MIN_SCORE]

    # Nothing relevant: hand over to a person without calling the LLM
    if not matches and not chunks:
        return {"suggestion": Suggestion.FALLBACK_MESSAGE, "based_on": []}

    # Augmentation: put both sources into the prompt
    history = "\n".join(f"- {t.title}: {t.resolution}" for t in matches) or "None"
    documents = "\n---\n".join(c.content for c in chunks) or "None"
    prompt = (
        f"New ticket: {ticket.title}\n{ticket.description}\n\n"
        f"Past fixes:\n{history}\n\nDocuments:\n{documents}"
    )

    # Generation: ask the model
    try:
        client = OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
        reply = client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": Suggestion.SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
    except OpenAIError as exc:
        raise AppError(ErrorCode.LLM_UNAVAILABLE) from exc

    return {
        "suggestion": reply.choices[0].message.content,
        "based_on": [t.id for t in matches] + [c.id for c in chunks],
    }