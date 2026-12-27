"""add ticket assignment and document ticket link

Revision ID: bb50f684c84f
Revises: afa212584feb
Create Date: 2026-12-27 11:17:42.417108

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bb50f684c84f'
down_revision: Union[str, Sequence[str], None] = 'afa212584feb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Add the assignee on tickets and the ticket link on documents
def upgrade() -> None:
    for table, column, target in (
        ("tickets", "assigned_to_id", "users"),
        ("document_chunks", "ticket_id", "tickets"),
    ):
        op.add_column(table, sa.Column(column, sa.Uuid(), nullable=True))
        op.create_foreign_key(f"fk_{table}_{column}", table, target, [column], ["id"])
        op.create_index(f"ix_{table}_{column}", table, [column])


# Undo everything, newest first
def downgrade() -> None:
    for table, column in (("document_chunks", "ticket_id"), ("tickets", "assigned_to_id")):
        op.drop_index(f"ix_{table}_{column}", table_name=table)
        op.drop_constraint(f"fk_{table}_{column}", table, type_="foreignkey")
        op.drop_column(table, column)