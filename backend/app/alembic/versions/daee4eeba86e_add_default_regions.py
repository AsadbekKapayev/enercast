"""add default regions

Revision ID: daee4eeba86e
Revises: fe56fa70289e
Create Date: 2026-05-04
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "daee4eeba86e"
down_revision = "fe56fa70289e"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "region",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("timezone", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.execute("""
        INSERT INTO region (id, name, latitude, longitude, timezone)
        VALUES
        ('11111111-1111-1111-1111-111111111111', 'Almaty', 43.2567, 76.9286, 'Asia/Almaty'),
        ('22222222-2222-2222-2222-222222222222', 'London', 51.5072, -0.1276, 'Europe/London')
    """)


def downgrade():
    op.drop_table("region")