import os
from src.db_client import DBClient

def run_tests():
    db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'sample.db'))
    client = DBClient(f"sqlite:///{db_path}")

    print("--- 1. Initial Tables ---")
    print(client.get_tables())

    print("\n--- 2. Create Table ---")
    client.execute_query("CREATE TABLE test_table (id INTEGER PRIMARY KEY, name TEXT)")
    print("Tables after create:", client.get_tables())

    print("\n--- 3. Add Column ---")
    client.add_column("test_table", "age", "INTEGER")
    print("Schema:", client.get_table_schema("test_table"))

    print("\n--- 4. Insert Row ---")
    client.insert_row("test_table", {"name": "Test User", "age": 25})
    columns, rows = client.get_table_data("test_table")
    print("Rows:", rows)

    print("\n--- 5. Update Cell ---")
    client.update_cell("test_table", "id", 1, "name", "Updated User")
    _, rows = client.get_table_data("test_table")
    print("Rows after update:", rows)

    print("\n--- 6. Raw SQL SELECT ---")
    cols, raw_rows = client.execute_query("SELECT * FROM test_table WHERE age > 20")
    print("Raw SQL rows:", raw_rows)

    print("\n--- 7. Delete Row ---")
    client.delete_row("test_table", "id", 1)
    _, rows = client.get_table_data("test_table")
    print("Rows after delete:", rows)

    print("\n--- 8. Delete Column ---")
    client.delete_column("test_table", "age")
    print("Schema after delete column:", client.get_table_schema("test_table"))

    print("\n--- 9. Drop Table ---")
    client.drop_table("test_table")
    print("Tables after drop:", client.get_tables())

if __name__ == "__main__":
    run_tests()
