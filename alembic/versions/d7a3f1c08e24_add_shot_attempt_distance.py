"""add shot attempt distance

Revision ID: d7a3f1c08e24
Revises: c4e2a9d71f3b
Create Date: 2026-11-28 12:00:00.000000

Adds ``shot_attempt_events.distance`` (shooter → recipient, cm) plus an index
for range filtering. Nullable: existing rows stay null until the
``shot_attempts`` stat (now version 3) is re-materialized, and a direct hit
whose shooter has no trusted position keeps it null.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd7a3f1c08e24'
down_revision: Union[str, Sequence[str], None] = 'c4e2a9d71f3b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('shot_attempt_events', sa.Column('distance', sa.Float(), nullable=True))
    op.create_index('idx_shotatt_distance', 'shot_attempt_events', ['distance'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('idx_shotatt_distance', table_name='shot_attempt_events')
    op.drop_column('shot_attempt_events', 'distance')
