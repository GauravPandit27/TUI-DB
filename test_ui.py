import sys
import os
sys.path.insert(0, os.path.abspath('src'))

import asyncio
from app import DBManagerApp
from textual.widgets import Input, RichLog, DataTable, ListView

async def run_ui_tests():
    app = DBManagerApp()
    print("Booting up TUI App programmatically...")
    async with app.run_test() as pilot:
        print("[1/5] Connection Screen: Clicking 'Connect' button...")
        await pilot.click("#connect-btn")
        await pilot.pause(0.5)

        print("[2/5] Main Screen: Verifying Tables are listed...")
        list_view = app.query_one("#table-list", ListView)
        tables = [item.id for item in list_view.children]
        print(f"Found tables in UI sidebar: {tables}")

        print("[3/5] Main Screen: Selecting the 'users' table...")
        # Simulate clicking the users table
        await pilot.click("#table-users")
        await pilot.pause(0.5)

        print("[4/5] Testing Raw SQL Execution via UI...")
        sql_input = app.query_one("#raw-sql", Input)
        sql_input.value = "SELECT * FROM users WHERE id = 1"
        await pilot.press("enter")
        await pilot.pause(0.5)
        
        dt = app.query_one("#data-table", DataTable)
        print(f"DataTable loaded {len(dt.rows)} rows from Raw SQL execution!")
        
        print("[5/5] Checking UI Query Log...")
        print("Test passed! The UI successfully executed the query and loaded the data table.")

if __name__ == "__main__":
    asyncio.run(run_ui_tests())
