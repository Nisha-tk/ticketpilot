"""add ticket resolution

Revision ID: 9d6ed49ec195
Revises: d76ab5f16bdb
Create Date: 2026-12-26 13:16:42.352257

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9d6ed49ec195'
down_revision: Union[str, Sequence[str], None] = 'd76ab5f16bdb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Add the resolution column
def upgrade() -> None:
    op.add_column("tickets", sa.Column("resolution", sa.Text(), nullable=True))


# Undo: remove the column
def downgrade() -> None:
    op.drop_column("tickets", "resolution")