from alembic import context
from sqlalchemy import create_engine
from shared.config import settings
from shared.models import Base
from services.threat_intelligence import models as threat_models
from services.audit_logging import models as audit_models
from services.vulnerabilities import models as vulnerability_models
from services.notifications import models as notification_models
from services.playbooks import models as playbook_models


def run_migrations_offline():
    context.configure(url=settings().database_url, target_metadata=Base.metadata, literal_binds=True, dialect_opts={'paramstyle': 'named'})
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    engine = create_engine(settings().database_url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
