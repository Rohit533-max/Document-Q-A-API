"""align document storage with current models

Revision ID: f149ab3102cd
Revises: 88ea0d24c553
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f149ab3102cd"
down_revision: Union[str, Sequence[str], None] = "88ea0d24c553"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "document_table",
        "content",
        existing_type=sa.Text(),
        type_=sa.LargeBinary(),
        postgresql_using="convert_to(content, 'UTF8')",
    )
    op.create_table(
        "document_chunks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_id"], ["document_table.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_document_chunks_id", "document_chunks", ["id"])


def downgrade() -> None:
    op.drop_index("ix_document_chunks_id", table_name="document_chunks")
    op.drop_table("document_chunks")
    op.alter_column(
        "document_table",
        "content",
        existing_type=sa.LargeBinary(),
        type_=sa.Text(),
        postgresql_using="convert_from(content, 'UTF8')",
    )
