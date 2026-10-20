"""Export combined reference DDL/field metadata from the private evidence session."""
import os,json
from pathlib import Path
session=json.loads(Path('_local/sprint1-session.json').read_text());os.environ.update(session['env'])
from shared.models import Base
import services.threat_intelligence.models, services.audit_logging.models, services.vulnerabilities.models, services.notifications.models, services.playbooks.models
from sqlalchemy.schema import CreateTable,CreateIndex
from sqlalchemy.dialects import postgresql
models=[]
for table in Base.metadata.sorted_tables:
 models.append({'table':table.name,'fields':[{'name':c.name,'type':str(c.type),'nullable':c.nullable,'primary_key':c.primary_key,'foreign_keys':[fk.target_fullname for fk in c.foreign_keys]}for c in table.columns]})
Path('docs/team-database-models.json').write_text(json.dumps(models,indent=2)+'\n')
ddl=['-- Reference DDL exported from the combined SQLAlchemy metadata.','-- Use Alembic migrations to initialize/upgrade the database; this file documents tables.','-- Migration-only triggers are defined in migrations/versions, not in this metadata export.']
for table in Base.metadata.sorted_tables:
 ddl.append(str(CreateTable(table).compile(dialect=postgresql.dialect()))+';')
 for index in table.indexes:ddl.append(str(CreateIndex(index).compile(dialect=postgresql.dialect()))+';')
Path('docs/team-database-schema.sql').write_text('\n'.join(line.rstrip() for line in '\n\n'.join(ddl).splitlines()).rstrip()+'\n')
print('Exported',len(models),'combined tables without database records or credentials.')
