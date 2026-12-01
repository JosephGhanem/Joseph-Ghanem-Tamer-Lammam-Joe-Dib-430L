"""Index asset history pagination and analyst-to-asset lookups."""
from alembic import op

revision = 'joseph02_query_indexes'
down_revision = 'fd7caa095b58'


def upgrade():
    op.create_index('ix_asset_history_asset_id_id', 'asset_history', ['asset_id', 'id'])
    op.create_index('ix_incidents_analyst_asset', 'incidents', ['assigned_analyst_id', 'asset_id'])


def downgrade():
    op.drop_index('ix_incidents_analyst_asset', table_name='incidents')
    op.drop_index('ix_asset_history_asset_id_id', table_name='asset_history')
