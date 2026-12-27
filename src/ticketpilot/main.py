# Imports: FastAPI, DB access, routers and error handlers
from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session
from ticketpilot.api import documents
from ticketpilot.api import tickets
from ticketpilot.core.database import get_db
from ticketpilot.core.exceptions import register_exception_handlers
from ticketpilot.api import tenants, tickets

# Creates the app and connects error handlers and routes
app = FastAPI(title="TicketPilot")
register_exception_handlers(app)
app.include_router(tickets.router)
app.include_router(documents.router)
# Registers tenant endpoints
app.include_router(tenants.router)


# Confirms the API is running
@app.get("/health")
def health():
    return {"status": "ok"}


# Confirms the API can reach the database
@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "ok"}