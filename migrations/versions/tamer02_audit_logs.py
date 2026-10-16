"""Add immutable audit logs and durable delivery receipts."""
from alembic import op
import sqlalchemy as sa

revision = 'tamer02'
down_revision = 'tamer01'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('logs',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='RESTRICT'), nullable=True),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('severity', sa.String(15), nullable=False),
        sa.Column('related_service', sa.String(60), nullable=False),
        sa.CheckConstraint("severity IN ('Information','Warning','Error','Critical')", name='log_severity'))
    for column in ['user_id', 'action', 'timestamp', 'severity', 'related_service']:
        op.create_index('ix_logs_' + column, 'logs', [column])
    op.create_table('audit_receipts',
        sa.Column('key', sa.String(200), primary_key=True),
        sa.Column('payload_hash', sa.String(64), nullable=False),
        sa.Column('log_id', sa.Integer(), nullable=False))
    op.execute("""CREATE FUNCTION tamer_reject_log_update() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN RAISE EXCEPTION 'Audit records cannot be updated' USING ERRCODE = '23514'; END;
    $$""")
    op.execute('CREATE TRIGGER logs_no_update BEFORE UPDATE ON logs FOR EACH ROW EXECUTE FUNCTION tamer_reject_log_update()')


def downgrade():
    op.execute('DROP TRIGGER logs_no_update ON logs')
    op.execute('DROP FUNCTION tamer_reject_log_update()')
    op.drop_table('audit_receipts')
    op.drop_table('logs')
