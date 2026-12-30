"""add conversation mode

Revision ID: 26f3e62498f6
Revises: 0dfa6205bdcd
Create Date: 2026-12-30 16:21:06.068383

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '26f3e62498f6'
down_revision: Union[str, Sequence[str], None] = '0dfa6205bdcd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "conversations",
        sa.Column(
            "mode",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'knowledge'"),
        ),
        schema="app_data",
    )

    op.create_check_constraint(
        "ck_conversations_mode",
        "conversations",
        "mode IN ('knowledge', 'general')",
        schema="app_data",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_conversations_mode",
        "conversations",
        schema="app_data",
        type_="check",
    )

    op.drop_column(
        "conversations",
        "mode",
        schema="app_data",
    )
