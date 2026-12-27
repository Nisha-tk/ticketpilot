# Usage: create_superadmin <email> <first_name>
import sys
from getpass import getpass

from ticketpilot.core.database import SessionLocal
from ticketpilot.services import auth_service

email, first_name = sys.argv[1:3]

# getpass hides what you type
password = getpass("Password: ")

with SessionLocal() as db:
    auth_service.create_superadmin(db, email, first_name, password)
    print("Superadmin created")