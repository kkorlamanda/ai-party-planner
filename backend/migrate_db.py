"""
Migration script to add missing columns to party_plans table.
"""
from backend.database import engine
from sqlalchemy import text

def migrate_db():
    print("Migrating database...")
    with engine.connect() as conn:
        # Check if columns exist (sqlite doesn't support IF NOT EXISTS for columns easily, so we try/except)
        
        columns_to_add = [
            ("budget_breakdown", "JSON"),
            ("timeline", "JSON"),
            ("checklist", "JSON"),
            ("final_summary", "TEXT"),
            ("total_estimated_cost", "FLOAT"),
            ("preferences", "JSON"),
            ("status", "VARCHAR") # Check if this exists first
        ]
        
        for col_name, col_type in columns_to_add:
            try:
                # SQLite syntax for adding column
                conn.execute(text(f"ALTER TABLE party_plans ADD COLUMN {col_name} {col_type}"))
                print(f"Added column {col_name}")
            except Exception as e:
                print(f"Column {col_name} might already exist or failed: {e}")
                
        conn.commit()
    print("Migration complete.")

if __name__ == "__main__":
    migrate_db()
