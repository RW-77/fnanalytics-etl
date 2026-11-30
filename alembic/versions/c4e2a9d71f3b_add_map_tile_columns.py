"""add map tile columns

Revision ID: c4e2a9d71f3b
Revises: 38375fccc0f0
Create Date: 2026-10-15 18:00:00.000000

Adds the high-res tile pyramid pointer to ``maps`` (``sync_map_tiles``):
source, the source's own version label, the S3 prefix, max zoom and sync
time. All nullable — a build with no matching source map keeps them null and
falls back to the 2k ``image_key``.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c4e2a9d71f3b'
down_revision: Union[str, Sequence[str], None] = '38375fccc0f0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('maps', sa.Column('tile_source', sa.String(length=30), nullable=True))
    op.add_column('maps', sa.Column('tile_label', sa.String(length=20), nullable=True))
    op.add_column('maps', sa.Column('tiles_prefix', sa.String(length=300), nullable=True))
    op.add_column('maps', sa.Column('tile_max_zoom', sa.Integer(), nullable=True))
    op.add_column('maps', sa.Column('tiles_synced_at', sa.DateTime(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('maps', 'tiles_synced_at')
    op.drop_column('maps', 'tile_max_zoom')
    op.drop_column('maps', 'tiles_prefix')
    op.drop_column('maps', 'tile_label')
    op.drop_column('maps', 'tile_source')
