from sqlalchemy import create_engine, inspect, text
from typing import List, Dict, Any, Tuple

class DBClient:
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.engine = create_engine(connection_string)
        self.inspector = inspect(self.engine)

    def refresh_inspector(self):
        """Refresh the inspector cache to see new columns/tables."""
        self.inspector = inspect(self.engine)

    def get_tables(self) -> List[str]:
        """Returns a list of table names in the database."""
        self.refresh_inspector()
        return self.inspector.get_table_names()

    def get_table_schema(self, table_name: str) -> List[Dict[str, Any]]:
        """Returns the schema for a given table."""
        self.refresh_inspector()
        try:
            return self.inspector.get_columns(table_name)
        except Exception:
            return []

    def get_primary_key(self, table_name: str) -> str:
        """Returns the first primary key column name, or None."""
        try:
            pk_constraint = self.inspector.get_pk_constraint(table_name)
            if pk_constraint and pk_constraint.get('constrained_columns'):
                return pk_constraint['constrained_columns'][0]
            columns = self.get_table_schema(table_name)
            if columns:
                return columns[0]['name']
        except Exception:
            pass
        return None

    def get_table_data(self, table_name: str, limit: int = 100) -> Tuple[List[str], List[tuple]]:
        """Returns (columns, rows) for a given table."""
        query = text(f"SELECT * FROM {table_name} LIMIT :limit")
        with self.engine.connect() as conn:
            result = conn.execute(query, {"limit": limit})
            columns = list(result.keys())
            rows = [tuple(row) for row in result.fetchall()]
            return columns, rows

    def execute_query(self, sql_query: str, params: dict = None) -> Tuple[List[str], List[tuple]]:
        """Executes an arbitrary SQL query and returns (columns, rows)."""
        if params is None:
            params = {}
        with self.engine.connect() as conn:
            result = conn.execute(text(sql_query), params)
            if result.returns_rows:
                columns = list(result.keys())
                rows = [tuple(row) for row in result.fetchall()]
                conn.commit()
                return columns, rows
            conn.commit()
            return [], []
            
    def add_column(self, table_name: str, column_name: str, data_type: str):
        query = f"ALTER TABLE {table_name} ADD COLUMN {column_name} {data_type}"
        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

    def delete_column(self, table_name: str, column_name: str):
        query = f"ALTER TABLE {table_name} DROP COLUMN {column_name}"
        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

    def rename_column(self, table_name: str, old_col: str, new_col: str):
        query = f"ALTER TABLE {table_name} RENAME COLUMN {old_col} TO {new_col}"
        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

    def rename_table(self, old_name: str, new_name: str):
        query = f"ALTER TABLE {old_name} RENAME TO {new_name}"
        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

    def drop_table(self, table_name: str):
        query = f"DROP TABLE {table_name}"
        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

    def create_table(self, table_name: str):
        query = f"CREATE TABLE {table_name} (id INTEGER PRIMARY KEY AUTOINCREMENT)"
        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

    def delete_row(self, table_name: str, id_col: str, id_val: Any):
        query = f"DELETE FROM {table_name} WHERE {id_col} = :id_val"
        with self.engine.connect() as conn:
            conn.execute(text(query), {"id_val": id_val})
            conn.commit()

    def update_cell(self, table_name: str, id_col: str, id_val: Any, column_name: str, new_value: Any):
        query = f"UPDATE {table_name} SET {column_name} = :new_value WHERE {id_col} = :id_val"
        with self.engine.connect() as conn:
            conn.execute(text(query), {"new_value": new_value, "id_val": id_val})
            conn.commit()

    def insert_row(self, table_name: str, data: Dict[str, Any]):
        if not data:
            # Fallback to default values if nothing was provided
            query = f"INSERT INTO {table_name} DEFAULT VALUES"
            with self.engine.connect() as conn:
                conn.execute(text(query))
                conn.commit()
            return

        columns = ", ".join(data.keys())
        placeholders = ", ".join([f":{k}" for k in data.keys()])
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        with self.engine.connect() as conn:
            conn.execute(text(query), data)
            conn.commit()
