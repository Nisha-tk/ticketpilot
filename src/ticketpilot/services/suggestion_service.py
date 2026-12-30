# AI suggestion from past fixes and documents
from uuid import UUID

from openai import OpenAI, OpenAIError
from sqlalchemy.orm import Session

from ticketpilot.core.config import settings
from ticketpilot.core.constants import ErrorCode, Suggestion, TicketStatus
from ticketpilot.core.exceptions import AppError
from ticketpilot.models import Ticket, User
from ticketpilot.repositories import document_repository, ticket_repository
from ticketpilot.services import access, assignment_service, embedding_service


# Finds close resolved tickets and document chunks
def _retrieve(db: Session, ticket: Ticket) -> tuple[list, list]:
    # Embed now if the worker has not finished yet
    if ticket.embedding is None:
        ticket.embedding = embedding_service.embed_ticket(ticket.title, ticket.description)
        db.commit()
    tickets = ticket_repository.find_similar(
        db, ticket, Suggestion.MAX_MATCHES, resolved_only=True)
    chunks = document_repository.find_similar(
        db, ticket.tenant_id, ticket.id, ticket.embedding, Suggestion.MAX_MATCHES)
    close = lambda rows: [item for item, d in rows if 1 - d >= Suggestion.MIN_SCORE]
    return close(tickets), close(chunks)


# Is this reply empty, or the fallback sentence with small differences?
def _is_no_answer(reply: str) -> bool:
    # Ignore capitals, line breaks, extra spaces, quotes and the final full stop
    def simple(text: str) -> str:
        return " ".join(text.split()).strip(Suggestion.IGNORED_EDGES).casefold()
    return simple(reply) in ("", simple(Suggestion.FALLBACK_MESSAGE))


# Asks the LLM using only the retrieved sources
def _ask_llm(ticket: Ticket, tickets: list, chunks: list) -> str:
    fixes = "\n".join(f"- {t.title}: {t.resolution}" for t in tickets) or "None"
    documents = "\n---\n".join(c.content for c in chunks) or "None"
    prompt = (f"New ticket: {ticket.title}\n{ticket.description}\n\n"
              f"Past fixes:\n{fixes}\n\nDocuments:\n{documents}")
    try:
        client = OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
        reply = client.chat.completions.create(
            model=settings.llm_model,
            messages=[{"role": "system", "content": Suggestion.SYSTEM_PROMPT},
                      {"role": "user", "content": prompt}])
    except OpenAIError as exc:
        raise AppError(ErrorCode.LLM_UNAVAILABLE) from exc
    return (reply.choices[0].message.content or "").strip()


# Suggests a fix; with no answer, the ticket goes to support
def suggest_fix(db: Session, user: User, ticket_id: UUID) -> dict:
    ticket = access.visible_ticket(db, user, ticket_id)
    if len(ticket.description.split()) < Suggestion.MIN_WORDS:
        return {"suggestion": Suggestion.MORE_INFO_MESSAGE, "based_on": []}

    tickets, chunks = _retrieve(db, ticket)
    answer = (_ask_llm(ticket, tickets, chunks) if tickets or chunks
              else Suggestion.FALLBACK_MESSAGE)

    # No answer: show the standard message and send an open ticket to support
    if _is_no_answer(answer):
        answer = Suggestion.FALLBACK_MESSAGE
        if ticket.status == TicketStatus.OPEN:
            assignment_service.escalate(db, ticket)
    return {"suggestion": answer, "based_on": [x.id for x in [*tickets, *chunks]]}