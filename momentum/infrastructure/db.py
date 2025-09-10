from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from momentum.infrastructure.config import DATABASE_URL

# Create engine and session factory
# Note: echo=True enables SQL echoing — useful in dev. Turn off in production.
# The "future" flag is a mechanism to allow a seamless shift from prior versions of SQLAlchemy to the new v2.0
engine = create_engine(DATABASE_URL, echo=True, future=True)

SessionLocal = sessionmaker(engine, autoflush=False, autocommit=False, future=True)

def init_db():
    """
    Create DB tables defined in models.py.
    Call this once at startup (or on each run for a PoC).
    """
    from momentum.models.activity import Base
    Base.metadata.create_all(bind=engine)