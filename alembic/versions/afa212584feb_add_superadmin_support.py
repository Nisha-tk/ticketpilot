"""add superadmin support

Revision ID: afa212584feb
Revises: 722df19a1f98
Create Date: 2026-12-27 08:16:31.638421

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'afa212584feb'
down_revision: Union[str, Sequence[str], None] = '722df19a1f98'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Add the active flag and allow users without a tenant
def upgrade() -> None:
    op.add_column("tenants", sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False))
    op.alter_column("users", "tenant_id", existing_type=sa.Uuid(), nullable=True)



# Undo both changes
def downgrade() -> None:
    op.alter_column("users", "tenant_id", existing_type=sa.Uuid(), nullable=False)
    op.drop_column("tenants", "is_active")
