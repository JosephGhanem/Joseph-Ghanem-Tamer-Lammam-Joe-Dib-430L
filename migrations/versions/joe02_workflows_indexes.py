"""Create workflow reminder receipts and indexes for ordered service queries."""
from alembic import op
import sqlalchemy as sa

revision = 'joe02'
down_revision = 'sprint2_tamer_joseph_merge'
branch_labels = None
depends_on = None

INDEXES = (
    ('ix_vulnerabilities_severity_id', 'vulnerabilities', ['severity', 'id']),
    ('ix_notifications_user_id_id', 'notifications', ['user_id', 'id']),
    ('ix_action_history_playbook_id_id', 'action_history', ['playbook_id', 'id']),
)


def upgrade():
    op.create_table('workflow_reminders', sa.Column('source_id', sa.Integer(), primary_key=True, autoincrement=False))
    for name, table, columns in INDEXES:
        op.create_index(name, table, columns)


def downgrade():
    for name, table, _ in reversed(INDEXES):
        op.drop_index(name, table_name=table)
    op.drop_table('workflow_reminders')
