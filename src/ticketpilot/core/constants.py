from enum import Enum
from http import HTTPStatus



from enum import StrEnum  # needs Python 3.11+

# Page size limits for list endpoints
class Pagination:
    DEFAULT_SIZE = 20
    MAX_SIZE = 100


# Settings for similar-ticket search
class SimilarSearch:
    DEFAULT_LIMIT = 5
    MAX_LIMIT = 20

# Embedding model and the length of its vectors
class Embedding:
    MODEL_NAME = "BAAI/bge-small-en-v1.5"
    DIMENSIONS = 384


# Fields tickets can be grouped by
class TicketGroupBy(StrEnum):
    STATUS = "status"
    CREATOR = "created_by_id"
    DAY = "day"


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class ErrorCode(Enum):
    TENANT_NOT_FOUND = (HTTPStatus.NOT_FOUND, "Tenant {tenant_id} not found")
    TICKET_EXISTS = (HTTPStatus.CONFLICT, "Ticket '{external_id}' already exists")
    TENANT_EXISTS = (HTTPStatus.CONFLICT, "Tenant '{name}' already exists")
    TICKET_NOT_FOUND = (HTTPStatus.NOT_FOUND, "Ticket {ticket_id} not found")
    QUEUE_UNAVAILABLE = (HTTPStatus.SERVICE_UNAVAILABLE, "Upload queue is unavailable, try again")
    BAD_DOCUMENT = (
        HTTPStatus.BAD_REQUEST,
        "Upload a non-empty .txt, .md, .csv, .pdf or .docx file under 1 MB",
    )

    def __init__(self, status: HTTPStatus, message: str):
        self.status = status
        self.message = message



# Settings for AI suggestions
class Suggestion:
    MAX_MATCHES = 3
    MIN_SCORE = 0.72  # tune with your own tickets
    FALLBACK_MESSAGE = "This is beyond what I can fix. Please contact the support team."
    MIN_WORDS = 3  # shorter tickets are too vague
    MORE_INFO_MESSAGE = "Please give more details: the error message, when it started and what you tried."
    SYSTEM_PROMPT = (
        "Answer ONLY from the sources, in at most 4 short steps. "
        "If details are missing to choose a fix, reply exactly: " + MORE_INFO_MESSAGE + " "
        "If the sources do not solve it, reply exactly: " + FALLBACK_MESSAGE
    )

# Add inside class ErrorCode
    LLM_UNAVAILABLE = (HTTPStatus.BAD_GATEWAY, "AI service is unavailable")



# Limits for uploaded documents
class Document:
    ALLOWED_TYPES = (".txt", ".md")
    MAX_BYTES = 1_000_000
    CHUNK_SIZE = 1000     # characters per chunk
    CHUNK_OVERLAP = 150   # repeated so a step isn't cut off between chunks
    ALLOWED_TYPES = (".txt", ".md", ".csv", ".pdf", ".docx")
# Add inside class ErrorCode
    BAD_DOCUMENT = (HTTPStatus.BAD_REQUEST, "Upload a non-empty UTF-8 .txt or .md file under 1 MB")

