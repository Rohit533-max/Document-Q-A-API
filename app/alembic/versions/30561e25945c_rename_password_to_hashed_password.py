"""rename password to hashed_password

Revision ID: 30561e25945c
Revises: 20261127_1933
Create Date: 2026-12-03 23:19:23.673873

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '30561e25945c'
down_revision: Union[str, Sequence[str], None] = '20261127_1933'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "user_table",
        "password",
        new_column_name="hashed_password"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "user_table",
        "hashed_password",
        new_column_name="password"
    )
