"""Add Tamer's threat indicator table without modifying Joseph's tables."""
from alembic import op
import sqlalchemy as sa

revision = 'tamer01'
down_revision = '2bb43dc99c8d'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('threats',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('threat_type', sa.String(30), nullable=False),
        sa.Column('threat_value', sa.String(512), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('severity', sa.String(15), nullable=False),
        sa.Column('source', sa.String(255), nullable=False),
        sa.Column('date_added', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('threat_type', 'threat_value', name='uq_threat_indicator'),
        sa.CheckConstraint("threat_type IN ('IP Address','Domain','File Hash','Malware Signature','Other indicators')", name='threat_type'),
        sa.CheckConstraint("severity IN ('Low','Medium','High','Critical')", name='threat_severity'))
    op.create_index('ix_threats_severity', 'threats', ['severity'])
    op.create_index('ix_threats_date_added', 'threats', ['date_added'])


def downgrade():
    op.drop_table('threats')
