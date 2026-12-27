"""add document uploader

Revision ID: b314eb32e4d1
Revises: bb50f684c84f
Create Date: 2026-12-27 11:20:38.175255

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b314eb32e4d1'
down_revision: Union[str, Sequence[str], None] = 'bb50f684c84f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Add the uploader column, its foreign key and index
def upgrade() -> None:
    op.add_column("document_chunks", sa.Column("uploaded_by_id", sa.Uuid(), nullable=True))
    op.create_foreign_key("fk_document_chunks_uploaded_by_id", "document_chunks",
                          "users", ["uploaded_by_id"], ["id"])
    op.create_index("ix_document_chunks_uploaded_by_id", "document_chunks", ["uploaded_by_id"])


# Undo, in reverse order
def downgrade() -> None:
    op.drop_index("ix_document_chunks_uploaded_by_id", table_name="document_chunks")
    op.drop_constraint("fk_document_chunks_uploaded_by_id", "document_chunks", type_="foreignkey")
    op.drop_column("document_chunks", "uploaded_by_id")
