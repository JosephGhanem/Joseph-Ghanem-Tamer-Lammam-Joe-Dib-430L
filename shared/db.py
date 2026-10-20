from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from shared.config import settings

# PostgreSQL renders timestamptz values in the connection's timezone. Keep
# reloaded records consistent with Python's UTC timestamps and API responses,
# regardless of the server, database, or login role's timezone default.
engine = create_engine(
    settings().database_url,
    pool_pre_ping=True,
    connect_args={'options': '-c timezone=UTC'},
)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def get_db():
    with SessionLocal() as session:
        yield session
