"""Track committed changes to threats for report invalidation and index severity searches."""
from alembic import op
import sqlalchemy as sa

revision = 'tamer04'
down_revision = 'fd7caa095b58'


def upgrade():
    op.create_index('ix_threats_severity_id', 'threats', ['severity', 'id'])
    op.create_table(
        'threat_revision',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('revision', sa.BigInteger(), nullable=False),
    )
    op.execute("""
        CREATE FUNCTION bump_threat_revision() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            INSERT INTO threat_revision (id, revision) VALUES (1, 1)
            ON CONFLICT (id) DO UPDATE SET revision = threat_revision.revision + 1;
            RETURN NULL;
        END
        $$
    """)
    op.execute("""
        CREATE TRIGGER threat_revision_changed
        AFTER INSERT OR UPDATE OR DELETE OR TRUNCATE ON threats
        FOR EACH STATEMENT EXECUTE FUNCTION bump_threat_revision()
    """)


def downgrade():
    op.execute('DROP TRIGGER threat_revision_changed ON threats')
    op.execute('DROP FUNCTION bump_threat_revision()')
    op.drop_table('threat_revision')
    op.drop_index('ix_threats_severity_id', table_name='threats')
