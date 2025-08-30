"""Database initialization script."""

from sqlalchemy import text

from app.core.database import engine
from app.models import employee, user, payroll, job_posting, candidate, interview, offer, audit


def init_db() -> None:
    """Initialize the database with all tables."""
    try:
        # Import all models to ensure they're registered with SQLAlchemy
        # This will create all tables defined in the models
        
        # Create all tables
        employee.Base.metadata.create_all(bind=engine)
        
        print("✅ Database tables created successfully")
        
        # Verify tables exist
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name
            """))
            tables = [row[0] for row in result]
            print(f"📋 Available tables: {', '.join(tables)}")
            
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        raise


def drop_db() -> None:
    """Drop all database tables (use with caution!)."""
    try:
        employee.Base.metadata.drop_all(bind=engine)
        print("🗑️ All database tables dropped")
    except Exception as e:
        print(f"❌ Error dropping database: {e}")
        raise


if __name__ == "__main__":
    init_db()



