# App entry point
from fastapi import FastAPI

from ticketpilot.api import auth, documents, tenants, tickets, users
from ticketpilot.core.constants import Message
from ticketpilot.core.exceptions import register_exception_handlers
from ticketpilot.core.responses import ok

app = FastAPI(title="TicketPilot")
from fastapi.middleware.cors import CORSMiddleware

from ticketpilot.core.config import settings

# Let only our frontend call the API from a browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)
register_exception_handlers(app)

# All routers
for module in (auth, users, tenants, tickets, documents):
    app.include_router(module.router)


# Health check
@app.get("/health")
def health():
    return ok(Message.HEALTHY)