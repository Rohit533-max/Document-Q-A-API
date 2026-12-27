"""add embeddings vector column

Revision ID: 2a80eb0b586c
Revises: f149ab3102cd
Create Date: 2026-12-26 19:54:15.513997

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision: str = '2a80eb0b586c'
down_revision: Union[str, Sequence[str], None] = 'f149ab3102cd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.add_column(
        "document_chunks",
        sa.Column(
            "embeddings",
            Vector(384),
            nullable=True
        )
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("document_chunks","embeddings")
