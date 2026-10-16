"""Retain original actors when queued events arrive after user deletion."""
from alembic import op
import sqlalchemy as sa

revision = 'tamer03'
down_revision = 'tamer02'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('logs',sa.Column('original_user_id',sa.Integer(),nullable=True))
    op.create_index('ix_logs_original_user_id','logs',['original_user_id'])


def downgrade():
    op.drop_index('ix_logs_original_user_id',table_name='logs')
    op.drop_column('logs','original_user_id')
