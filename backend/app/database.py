import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def migrate_schema():
    """Add missing columns to existing database without dropping data."""
    db_path = settings.database_url.replace("sqlite:///", "")
    if not os.path.exists(db_path):
        return

    with engine.connect() as conn:
        inspector = __import__("sqlalchemy", fromlist=["inspect"]).inspect(conn)

        # Chemicals table migrations
        chem_cols = [c["name"] for c in inspector.get_columns("chemicals")] if inspector.has_table("chemicals") else []
        chem_additions = {
            "smiles": "VARCHAR(500)",
            "molecular_weight": "FLOAT",
            "log_p": "FLOAT",
            "h_bond_donors": "INTEGER",
            "h_bond_acceptors": "INTEGER",
            "rotatable_bonds": "INTEGER",
            "deepchem_toxicity": "FLOAT",
            "deepchem_env_hazard": "FLOAT",
            "predicted_ld50": "FLOAT",
        }
        for col, col_type in chem_additions.items():
            if col not in chem_cols:
                conn.execute(text(f"ALTER TABLE chemicals ADD COLUMN {col} {col_type}"))

        # Analysis table migrations
        analysis_cols = [c["name"] for c in inspector.get_columns("analyses")] if inspector.has_table("analyses") else []
        analysis_additions = {
            "docx_score": "FLOAT",
            "atom_economy": "FLOAT",
            "waste_score": "FLOAT",
            "energy_score": "FLOAT",
            "yield_score": "FLOAT",
            "e_factor": "FLOAT",
        }
        for col, col_type in analysis_additions.items():
            if col not in analysis_cols:
                conn.execute(text(f"ALTER TABLE analyses ADD COLUMN {col} {col_type}"))

        # Recommendations table migrations
        rec_cols = [c["name"] for c in inspector.get_columns("recommendations")] if inspector.has_table("recommendations") else []
        rec_additions = {
            "uncertainty_level": "VARCHAR(20) DEFAULT 'MEDIUM'",
            "limitations": "TEXT",
            "validation_status": "VARCHAR(20) DEFAULT 'PENDING'",
            "validation_message": "VARCHAR(500)",
            "prompt_version": "VARCHAR(50) DEFAULT '1.0'",
        }
        for col, col_type in rec_additions.items():
            if col not in rec_cols:
                conn.execute(text(f"ALTER TABLE recommendations ADD COLUMN {col} {col_type}"))

        conn.commit()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
