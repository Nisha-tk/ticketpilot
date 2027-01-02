# All fixed values of the app
from enum import Enum, StrEnum
from http import HTTPStatus


# User roles
class Role(StrEnum):
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    AGENT = "agent"
    USER = "user"


# Ticket states
class TicketStatus(StrEnum):
    OPEN = "open"
    ESCALATED = "escalated"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


# A ticket in one of these states cannot change its fix
FINISHED_STATUSES = (TicketStatus.RESOLVED, TicketStatus.CLOSED)


# Fields tickets can be grouped by
class TicketGroupBy(StrEnum):
    STATUS = "status"
    CREATOR = "created_by_id"
    DAY = "day"


# Page sizes
class Pagination:
    DEFAULT_SIZE = 20
    MAX_SIZE = 100


# Similar-ticket limits
class SimilarSearch:
    DEFAULT_LIMIT = 5
    MAX_LIMIT = 20


# Embedding model
class Embedding:
    MODEL_NAME = "BAAI/bge-small-en-v1.5"
    DIMENSIONS = 384


# Upload limits
class Document:
    ALLOWED_TYPES = (".txt", ".md", ".csv", ".pdf", ".docx")
    MAX_BYTES = 1_000_000
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 150


# AI suggestion settings
class Suggestion:
    MAX_MATCHES = 3
    MIN_SCORE = 0.72
    MIN_WORDS = 6
    FALLBACK_MESSAGE = "This is beyond what I can fix. Please contact the support team."
    MORE_INFO_MESSAGE = "Please give more details: the error message, when it started and what you tried."
    # Characters an LLM may add or drop around the fallback sentence
    IGNORED_EDGES = " .\"'"
    SYSTEM_PROMPT = (
        "Answer ONLY from the sources, in at most 4 short steps. "
        "If details are missing, reply exactly: " + MORE_INFO_MESSAGE + " "
        "If the sources do not solve it, reply exactly: " + FALLBACK_MESSAGE
    )


# Login settings
class Auth:
    ALGORITHM = "HS256"
    TOKEN_MINUTES = 30
    MIN_PASSWORD_LENGTH = 8


# Success messages for the frontend
class Message:
    HEALTHY = "Service is running"
    LOGGED_IN = "Logged in"
    LOGGED_OUT = "Logged out"
    PASSWORD_CHANGED = "Password changed, please log in again"
    CREATED = "Created successfully"
    LOADED = "Loaded successfully"
    UPDATED = "Updated successfully"
    ESCALATED = "Sent to support"
    ASSIGNED = "Ticket reassigned"
    DEACTIVATED = "Tenant deactivated"
    UPLOADED = "Upload accepted, processing"


# Error codes: HTTP status and message
class ErrorCode(Enum):
    TENANT_NOT_FOUND = (HTTPStatus.NOT_FOUND, "Tenant {tenant_id} not found")
    TENANT_EXISTS = (HTTPStatus.CONFLICT, "Tenant '{name}' already exists")
    TENANT_REQUIRED = (HTTPStatus.BAD_REQUEST, "tenant_id is required")
    TICKET_NOT_FOUND = (HTTPStatus.NOT_FOUND, "Ticket {ticket_id} not found")
    TICKET_EXISTS = (HTTPStatus.CONFLICT, "Ticket '{external_id}' already exists")
    TICKET_CLOSED = (HTTPStatus.CONFLICT, "Ticket is already finished")
    NO_AI_ANSWER = (HTTPStatus.CONFLICT, "There is no AI answer to confirm. Ask AI first")
    TICKET_REQUIRED = (HTTPStatus.BAD_REQUEST, "Agents must upload against a ticket")
    CANNOT_ESCALATE = (HTTPStatus.CONFLICT, "Ticket cannot be escalated")
    INVALID_ASSIGNEE = (HTTPStatus.BAD_REQUEST, "Assignee must be an agent in your organisation "
                                              "who did not raise the ticket")
    EMAIL_EXISTS = (HTTPStatus.CONFLICT, "A user with this email already exists")
    INVALID_CREDENTIALS = (HTTPStatus.UNAUTHORIZED, "Wrong email or password")
    INVALID_TOKEN = (HTTPStatus.UNAUTHORIZED, "Invalid or expired token")
    FORBIDDEN = (HTTPStatus.FORBIDDEN, "You are not allowed to do this")
    WRONG_PASSWORD = (HTTPStatus.BAD_REQUEST, "Current password is wrong")
    BAD_DOCUMENT = (HTTPStatus.BAD_REQUEST, "Upload a valid txt, md, csv, pdf or docx under 1 MB")
    LLM_UNAVAILABLE = (HTTPStatus.BAD_GATEWAY, "AI service is unavailable")
    QUEUE_UNAVAILABLE = (HTTPStatus.SERVICE_UNAVAILABLE, "Upload queue is unavailable")

    def __init__(self, status: HTTPStatus, message: str):
        self.status = status
        self.message = message