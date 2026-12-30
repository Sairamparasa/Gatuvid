"""add message citations

Revision ID: 0dfa6205bdcd
Revises: 1c410668d5ca
Create Date: 2026-12-30 15:35:14.911957
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "0dfa6205bdcd"
down_revision: Union[str, Sequence[str], None] = "1c410668d5ca"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "messages",
        sa.Column(
            "citations",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        schema="app_data",
    )

    op.create_check_constraint(
        "ck_messages_citations_array",
        "messages",
        "jsonb_typeof(citations) = 'array'",
        schema="app_data",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_messages_citations_array",
        "messages",
        schema="app_data",
        type_="check",
    )

    op.drop_column(
        "messages",
        "citations",
        schema="app_data",
    )