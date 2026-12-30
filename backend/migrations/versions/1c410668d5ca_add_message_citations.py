"""add message citations

Revision ID: 1c410668d5ca
Revises: 3114e50bd7db
Create Date: 2026-12-30 15:30:48.432494

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1c410668d5ca'
down_revision: Union[str, Sequence[str], None] = '3114e50bd7db'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
