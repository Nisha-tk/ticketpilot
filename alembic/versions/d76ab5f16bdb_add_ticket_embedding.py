"""add ticket embedding

Revision ID: d76ab5f16bdb
Revises: 34ce503a08b3
Create Date: 2026-12-26 11:52:37.290001

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = 'd76ab5f16bdb'
down_revision: Union[str, Sequence[str], None] = '34ce503a08b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Enable pgvector, then add the embedding column to tickets
def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.add_column("tickets", sa.Column("embedding", Vector(384), nullable=True))


# Undo: remove the embedding column
def downgrade() -> None:
    op.drop_column("tickets", "embedding")
