"""nullable elim/knock actor position and distance

Revision ID: e3b8d5a2f617
Revises: c6af0a18f6a8
Create Date: 2026-12-05 12:00:00.000000

Elims and knocks whose credited player has no known position are now kept
instead of dropped (``elims`` / ``knocks`` stats v2). Mostly storm, fall or
bleed-out finishes credited to a player who had already died. Their
``actor_x/y/z`` and ``distance`` are null, so those columns become nullable.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e3b8d5a2f617'
down_revision: Union[str, Sequence[str], None] = 'c6af0a18f6a8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = ('elimination_events', 'knock_events')
COLUMNS = ('actor_x', 'actor_y', 'actor_z', 'distance')


def upgrade() -> None:
    """Upgrade schema."""
    for table in TABLES:
        for column in COLUMNS:
            op.alter_column(table, column, existing_type=sa.Float(), nullable=True)


def downgrade() -> None:
    """Downgrade schema. Fails if any row has a null actor position; delete
    those rows (or downgrade the stats and reload) first."""
    for table in TABLES:
        for column in COLUMNS:
            op.alter_column(table, column, existing_type=sa.Float(), nullable=False)
