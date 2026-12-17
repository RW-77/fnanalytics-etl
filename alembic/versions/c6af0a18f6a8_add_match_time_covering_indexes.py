"""add (match_id, game_time_seconds) covering indexes; drop idx_fwe_time, idx_buildplaced_time

Revision ID: c6af0a18f6a8
Revises: d7a3f1c08e24
Create Date: 2026-11-30 12:00:00.000000

The website's players tab filters each event table by a few match ids and a
game-time window, then groups by player. With only single-column indexes,
Postgres answered a narrow window on fire_weapon_events by intersecting the
match index with idx_fwe_time — reading the time index across every match in
the database (~3M entries, 4-10 s). A (match_id, game_time_seconds) index reads
only the selected matches' slice of the window, and the INCLUDE columns are
everything those queries read, so they're index-only scans that never touch
the (large, mostly uncached) table.

The two single-column time indexes that caused the bad plan are dropped: every
query on those tables filters by match (the website's stat queries; the ETL
only deletes and inserts by match_id), so the new indexes serve them all.
damage_dealt_events' and shot_attempt_events' time indexes are small and kept.

Built and dropped CONCURRENTLY so writes aren't blocked; IF [NOT] EXISTS
because this was first done by hand on production (2026-11-30).
"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'c6af0a18f6a8'
down_revision: Union[str, Sequence[str], None] = 'd7a3f1c08e24'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


INDEXES = [
    ('idx_damage_match_time', 'damage_dealt_events',
     'actor_id, recipient_id, distance, damage_amount, weapon_type'),
    ('idx_shotatt_match_time', 'shot_attempt_events', 'actor_id, direct_hit'),
    ('idx_buildplaced_match_time', 'build_placed_events', 'builder_id'),
    ('idx_fwe_match_time', 'fire_weapon_events', 'actor_id, harvest, distance'),
]

# Superseded by the indexes above (created in 0b20b0747e3d and 3b60b8768696).
DROPPED = [
    ('idx_fwe_time', 'fire_weapon_events'),
    ('idx_buildplaced_time', 'build_placed_events'),
]


def upgrade() -> None:
    """Upgrade schema."""
    # CREATE INDEX CONCURRENTLY can't run inside a transaction.
    with op.get_context().autocommit_block():
        for name, table, include in INDEXES:
            op.execute(
                f'CREATE INDEX CONCURRENTLY IF NOT EXISTS {name} '
                f'ON {table} (match_id, game_time_seconds) INCLUDE ({include})'
            )
        for name, _ in DROPPED:
            op.execute(f'DROP INDEX CONCURRENTLY IF EXISTS {name}')


def downgrade() -> None:
    """Downgrade schema."""
    with op.get_context().autocommit_block():
        for name, table in DROPPED:
            op.execute(f'CREATE INDEX CONCURRENTLY IF NOT EXISTS {name} ON {table} (game_time_seconds)')
        for name, _, _ in INDEXES:
            op.execute(f'DROP INDEX CONCURRENTLY IF EXISTS {name}')
