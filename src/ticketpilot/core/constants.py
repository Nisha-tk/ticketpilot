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

    def __init__(self, status: HTTPStatus, message: str):
        self.status = status
        self.message = message