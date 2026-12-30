"""add message citations

Revision ID: 3114e50bd7db
Revises: 4f7cda7a32c0
Create Date: 2026-12-30 15:21:16.684964

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3114e50bd7db'
down_revision: Union[str, Sequence[str], None] = '4f7cda7a32c0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
