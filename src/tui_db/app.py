from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, Grid
from textual.widgets import Header, Footer, ListView, ListItem, Label, DataTable, RichLog, Input, Button, OptionList, DirectoryTree
from textual.widgets.option_list import Option
from textual.screen import Screen, ModalScreen
from textual.binding import Binding
import os
import datetime
from pathlib import Path
from typing import Iterable

from tui_db.db_client import DBClient

class ConnectionScreen(Screen):
    CSS = """
    ConnectionScreen { align: center middle; }
    #dialog { width: 60; height: auto; padding: 1; border: thick $primary 80%; background: $surface; }
    #question { width: 100%; content-align: center middle; text-style: bold; margin-bottom: 1; }
    #buttons { width: 100%; height: auto; align: center middle; margin-top: 1; }
    Button { margin: 0 1; }
    """
    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label("Enter Database Connection String", id="question")
            yield Input(value=f"sqlite:///{os.path.abspath(os.path.join(os.getcwd(), 'sample.db'))}", id="conn-input")
            with Horizontal(id="buttons"):
                yield Button("📂 Browse", variant="default", id="browse-btn")
                yield Button("Connect", variant="primary", id="connect-btn")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "connect-btn":
            self.dismiss(self.query_one("#conn-input", Input).value)
        elif event.button.id == "browse-btn":
            self.app.push_screen(FileBrowserModal(), self.handle_file_selected)
            
    def handle_file_selected(self, file_path: str):
        if file_path:
            self.query_one("#conn-input", Input).value = f"sqlite:///{file_path}"
            
class FilteredDirectoryTree(DirectoryTree):
    def filter_paths(self, paths: Iterable[Path]) -> Iterable[Path]:
        return [path for path in paths if path.is_dir() or path.suffix in [".db", ".sqlite", ".sqlite3"]]

class FileBrowserModal(ModalScreen[str]):
    CSS = """
    FileBrowserModal { align: center middle; }
    #browser-dialog { width: 80%; height: 80%; padding: 1; border: thick $primary 80%; background: $surface; }
    FilteredDirectoryTree { height: 1fr; margin-bottom: 1; }
    """
    def compose(self) -> ComposeResult:
        with Vertical(id="browser-dialog"):
            yield Label("Select a database file (.db, .sqlite)", id="question")
            yield FilteredDirectoryTree(os.getcwd(), id="tree")
            with Horizontal():
                yield Button("Cancel", variant="error", id="cancel-btn")
                
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel-btn":
            self.dismiss("")
            
    def on_directory_tree_file_selected(self, event: DirectoryTree.FileSelected) -> None:
        if event.path.suffix in [".db", ".sqlite", ".sqlite3"]:
            self.dismiss(str(event.path))

class ErrorModal(ModalScreen[None]):
    CSS = """
    ErrorModal { align: center middle; }
    #dialog { width: 50; height: auto; padding: 1; border: thick $error 80%; background: $surface; }
    #err-msg { color: $error; text-style: bold; margin-bottom: 1; }
    """
    def __init__(self, message: str):
        super().__init__()
        self.message = message

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label(f"❌ Validation Error\n\n{self.message}", id="err-msg")
            yield Button("OK", variant="error", id="ok-btn")
            
    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss()

class RowActionMenu(ModalScreen[str]):
    CSS = """
    RowActionMenu { align: center middle; }
    #menu { width: 40; height: auto; border: thick $background 80%; background: $surface; }
    """
    def compose(self) -> ComposeResult:
        yield OptionList(
            Option("✏️ Edit Cell", id="edit_cell"),
            Option("🗑️ Clear Cell (NULL)", id="clear_cell"),
            Option("❌ Delete Row", id="delete_row"),
            Option("➕ Add Row", id="add_row"),
            Option("🚫 Cancel", id="cancel"),
            id="menu"
        )
    def on_option_list_option_selected(self, event: OptionList.OptionSelected):
        self.dismiss(event.option.id)

class ColumnActionMenu(ModalScreen[str]):
    CSS = """
    ColumnActionMenu { align: center middle; }
    #menu { width: 40; height: auto; border: thick $background 80%; background: $surface; }
    """
    def compose(self) -> ComposeResult:
        yield OptionList(
            Option("📝 Rename Column", id="rename_col"),
            Option("💥 Delete Column", id="delete_col"),
            Option("🆕 Add Column", id="add_col"),
            Option("🚫 Cancel", id="cancel"),
            id="menu"
        )
    def on_option_list_option_selected(self, event: OptionList.OptionSelected):
        self.dismiss(event.option.id)

class TableActionMenu(ModalScreen[str]):
    CSS = """
    TableActionMenu { align: center middle; }
    #menu { width: 40; height: auto; border: thick $background 80%; background: $surface; }
    """
    def compose(self) -> ComposeResult:
        yield OptionList(
            Option("➕ Create Table", id="create_table"),
            Option("💥 Drop Table", id="drop_table"),
            Option("📝 Rename Table", id="rename_table"),
            Option("🚫 Cancel", id="cancel"),
            id="menu"
        )
    def on_option_list_option_selected(self, event: OptionList.OptionSelected):
        self.dismiss(event.option.id)


class AddRowModal(ModalScreen[dict]):
    CSS = """
    AddRowModal { align: center middle; }
    #dialog { width: 60; height: 80%; padding: 1; border: thick $background 80%; background: $surface; overflow: auto; }
    """
    def __init__(self, columns: list):
        super().__init__()
        self.columns = columns

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label("Add New Row")
            for col in self.columns:
                yield Input(placeholder=col, id=f"input-{col}")
            yield Button("Insert Row", variant="primary", id="submit-btn")
            
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit-btn":
            data = {}
            for col in self.columns:
                val = self.query_one(f"#input-{col}", Input).value
                if val:
                    data[col] = val
            self.dismiss(data)


# Basic Single-Input Modals
class SingleInputModal(ModalScreen[str]):
    CSS = """
    SingleInputModal { align: center middle; }
    #dialog { width: 50; height: 12; padding: 1; border: thick $background 80%; background: $surface; }
    """
    def __init__(self, title: str, placeholder: str, current_value: str = ""):
        super().__init__()
        self.title = title
        self.placeholder = placeholder
        self.current_value = current_value

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label(self.title)
            yield Input(value=self.current_value, placeholder=self.placeholder, id="main-input")
            yield Button("Submit", variant="primary")
            
    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(self.query_one("#main-input", Input).value)

class NewColumnModal(ModalScreen[tuple]):
    CSS = """
    NewColumnModal { align: center middle; }
    #dialog { width: 50; height: 16; padding: 1; border: thick $background 80%; background: $surface; }
    """
    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label("Create New Column")
            yield Input(placeholder="Column Name (e.g. age)", id="col-name")
            yield Input(placeholder="Data Type (e.g. INTEGER, TEXT)", id="col-type")
            yield Button("Create", variant="primary")
    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss((self.query_one("#col-name", Input).value, self.query_one("#col-type", Input).value))


class DBManagerApp(App):
    """A Textual DB Manager App."""
    
    CSS = """
    Screen { layout: vertical; }
    #main-container { height: 2fr; }
    #sidebar { width: 30; border-right: solid green; }
    #data-view { width: 1fr; }
    #bottom-view { height: 1fr; border-top: solid green; layout: vertical; }
    #raw-sql { dock: top; }
    """
    
    BINDINGS = [
        Binding("q", "quit", "Quit", show=True),
        Binding("d", "toggle_dark", "Toggle Dark Mode", show=True),
        Binding("s", "toggle_schema", "Toggle Schema", show=True),
        Binding("t", "table_menu", "Table Menu", show=True),
    ]

    def __init__(self):
        super().__init__()
        self.db_client = None
        self.current_table = None
        self.is_schema_view = False
        self.table_columns = []
        self.primary_key_col = None
        
        self.edit_row_idx = None
        self.edit_col_idx = None
        self.selected_cell_value = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical():
            with Horizontal(id="main-container"):
                with Container(id="sidebar"):
                    yield Label("Tables", classes="title")
                    yield ListView(id="table-list")
                with Container(id="data-view"):
                    yield DataTable(id="data-table", cursor_type="cell")
            with Container(id="bottom-view"):
                yield Input(placeholder="Raw SQL Query (e.g. SELECT * FROM users) - Press Enter to run", id="raw-sql")
                yield RichLog(id="query-log", highlight=True, markup=True)
        yield Footer()

    async def on_mount(self) -> None:
        self.push_screen(ConnectionScreen(), self.handle_connection)

    async def handle_connection(self, connection_string: str):
        try:
            self.db_client = DBClient(connection_string)
            self.log_message(f"[bold blue]Connected to DB:[/bold blue] {self.db_client.connection_string}")
            await self.refresh_table_list()
        except Exception as e:
            self.log_message(f"[bold red]Connection Error:[/bold red] {e}")

    async def refresh_table_list(self):
        table_list = self.query_one("#table-list", ListView)
        await table_list.clear()  # Await the clear so items aren't deleted after insertion!
        try:
            tables = self.db_client.get_tables()
            for table in tables:
                table_list.append(ListItem(Label(table), id=f"table-{table}"))
        except Exception as e:
            self.log_message(f"[bold red]Error fetching tables:[/bold red] {e}")

    def on_list_view_selected(self, event: ListView.Selected):
        self.current_table = event.item.id.replace("table-", "")
        self.refresh_table_view()

    def action_toggle_schema(self):
        if not self.current_table: return
        self.is_schema_view = not self.is_schema_view
        self.refresh_table_view()

    def action_table_menu(self):
        self.push_screen(TableActionMenu(), self.handle_table_menu)

    def on_data_table_cell_selected(self, event: DataTable.CellSelected):
        if not self.current_table: return
        self.edit_row_idx = event.coordinate.row
        self.edit_col_idx = event.coordinate.column
        self.selected_cell_value = event.value
        self.push_screen(RowActionMenu(), self.handle_row_menu)

    def on_data_table_header_selected(self, event: DataTable.HeaderSelected):
        if not self.current_table: return
        self.edit_col_idx = event.column_index
        self.push_screen(ColumnActionMenu(), self.handle_column_menu)

    async def handle_table_menu(self, action: str):
        if not action or action == "cancel": return
        if action == "create_table":
            self.push_screen(SingleInputModal("Create Table", "Table Name"), self.execute_create_table)
        elif action == "drop_table":
            if self.current_table:
                self.log_message(f"Executing: [bold green]DROP TABLE {self.current_table}[/bold green]")
                self.db_client.drop_table(self.current_table)
                self.current_table = None
                await self.refresh_table_list()
                self.query_one("#data-table", DataTable).clear(columns=True)
        elif action == "rename_table":
            if self.current_table:
                self.push_screen(SingleInputModal("Rename Table", "New Name", self.current_table), self.execute_rename_table)

    def handle_column_menu(self, action: str):
        if not action or action == "cancel": return
        if action == "rename_col":
            old_col = self.table_columns[self.edit_col_idx]
            self.push_screen(SingleInputModal("Rename Column", "New Name", old_col), self.execute_rename_column)
        elif action == "delete_col":
            self.execute_delete_column()
        elif action == "add_col":
            self.push_screen(NewColumnModal(), self.handle_new_column)

    def handle_row_menu(self, action: str):
        if not action or action == "cancel": return
        if action == "edit_cell":
            if self.is_schema_view:
                self.log_message("[bold yellow]Cannot edit cells in schema view.[/bold yellow]")
                return
            self.push_screen(SingleInputModal("Edit Cell Value", "Value", str(self.selected_cell_value)), self.handle_edit_cell)
        elif action == "clear_cell":
            self.execute_clear_cell()
        elif action == "delete_row":
            self.execute_delete_row()
        elif action == "add_row":
            self.push_screen(AddRowModal(self.table_columns), self.execute_add_row)

    async def execute_create_table(self, name: str):
        if name:
            try:
                self.log_message(f"Executing: [bold green]CREATE TABLE {name} (id INTEGER PRIMARY KEY)[/bold green]")
                self.db_client.create_table(name)
                await self.refresh_table_list()
            except Exception as e:
                self.log_message(f"[bold red]Error creating table:[/bold red] {e}")

    async def execute_rename_table(self, new_name: str):
        if new_name and self.current_table:
            try:
                self.log_message(f"Executing: [bold green]ALTER TABLE {self.current_table} RENAME TO {new_name}[/bold green]")
                self.db_client.rename_table(self.current_table, new_name)
                self.current_table = new_name
                await self.refresh_table_list()
                self.refresh_table_view()
            except Exception as e:
                self.log_message(f"[bold red]Error renaming table:[/bold red] {e}")

    def execute_rename_column(self, new_name: str):
        if new_name and self.current_table:
            try:
                old_col = self.table_columns[self.edit_col_idx]
                self.log_message(f"Executing: [bold green]ALTER TABLE {self.current_table} RENAME COLUMN {old_col} TO {new_name}[/bold green]")
                self.db_client.rename_column(self.current_table, old_col, new_name)
                self.refresh_table_view()
            except Exception as e:
                self.log_message(f"[bold red]Error renaming column:[/bold red] {e}")

    def execute_delete_column(self):
        try:
            column_name = self.table_columns[self.edit_col_idx]
            self.log_message(f"Executing: [bold green]ALTER TABLE {self.current_table} DROP COLUMN {column_name}[/bold green]")
            self.db_client.delete_column(self.current_table, column_name)
            self.refresh_table_view()
        except Exception as e:
            self.log_message(f"[bold red]Error dropping column:[/bold red] {e}")

    def handle_new_column(self, result: tuple):
        if result:
            name, ctype = result
            if name and ctype:
                try:
                    self.log_message(f"Executing: [bold green]ALTER TABLE {self.current_table} ADD COLUMN {name} {ctype}[/bold green]")
                    self.db_client.add_column(self.current_table, name, ctype)
                    self.refresh_table_view()
                except Exception as e:
                    self.log_message(f"[bold red]Error adding column:[/bold red] {e}")

    def validate_value(self, column_name: str, value: str) -> tuple[bool, str, str]:
        """Validates a string value against the column's SQL type. Returns (is_valid, error_msg, formatted_value)."""
        schema = self.db_client.get_table_schema(self.current_table)
        col_type_str = ""
        for col in schema:
            if col['name'] == column_name:
                col_type_str = str(col['type']).upper()
                break
                
        if not col_type_str:
            return True, "", value
            
        if "INT" in col_type_str:
            try:
                int(value)
            except ValueError:
                return False, f"Column '{column_name}' expects an INTEGER.\nYou provided: '{value}'", value
        elif "REAL" in col_type_str or "FLOAT" in col_type_str or "NUMERIC" in col_type_str:
            try:
                float(value)
            except ValueError:
                return False, f"Column '{column_name}' expects a DECIMAL/FLOAT.\nYou provided: '{value}'", value
        elif "BOOL" in col_type_str:
            if value.lower() not in ['true', 'false', '1', '0', 'yes', 'no']:
                return False, f"Column '{column_name}' expects a BOOLEAN.\nValid values: True, False, 1, 0.", value
        elif "DATE" in col_type_str or "TIME" in col_type_str:
            try:
                from dateutil import parser
                parsed_date = parser.parse(value, fuzzy=True)
                # auto-align pattern
                is_time_only = ("TIME" in col_type_str and "DATE" not in col_type_str and "TIMESTAMP" not in col_type_str)
                is_datetime = ("DATETIME" in col_type_str or "TIMESTAMP" in col_type_str)
                
                if is_time_only:
                    formatted_val = parsed_date.strftime("%H:%M:%S")
                elif is_datetime:
                    formatted_val = parsed_date.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    formatted_val = parsed_date.strftime("%Y-%m-%d")
                return True, "", formatted_val
            except Exception:
                return False, f"Column '{column_name}' expects a DATE/TIME.\nYou provided: '{value}'", value
                
        return True, "", value

    def execute_add_row(self, data: dict):
        if data is not None:
            # Validate all inputs
            formatted_data = {}
            for col, val in data.items():
                is_valid, err_msg, formatted_val = self.validate_value(col, val)
                if not is_valid:
                    self.push_screen(ErrorModal(err_msg))
                    return
                formatted_data[col] = formatted_val

            try:
                self.log_message(f"Executing: [bold green]INSERT INTO {self.current_table}[/bold green]")
                self.db_client.insert_row(self.current_table, formatted_data)
                self.refresh_table_view()
            except Exception as e:
                self.log_message(f"[bold red]Error inserting row:[/bold red] {e}")

    def execute_delete_row(self):
        if self.is_schema_view: return
        try:
            dt = self.query_one("#data-table", DataTable)
            row_data = dt.get_row_at(self.edit_row_idx)
            if not self.primary_key_col:
                self.log_message("[bold yellow]Cannot delete: No primary key detected.[/bold yellow]")
                return
            pk_index = self.table_columns.index(self.primary_key_col)
            pk_value = row_data[pk_index]
            self.log_message(f"Executing: [bold green]DELETE FROM {self.current_table} WHERE {self.primary_key_col} = {pk_value}[/bold green]")
            self.db_client.delete_row(self.current_table, self.primary_key_col, pk_value)
            self.refresh_table_view()
        except Exception as e:
            self.log_message(f"[bold red]Error deleting row:[/bold red] {e}")

    def execute_clear_cell(self):
        if self.is_schema_view: return
        try:
            dt = self.query_one("#data-table", DataTable)
            row_data = dt.get_row_at(self.edit_row_idx)
            if not self.primary_key_col:
                self.log_message("[bold yellow]Cannot clear: No primary key detected.[/bold yellow]")
                return
            pk_index = self.table_columns.index(self.primary_key_col)
            pk_value = row_data[pk_index]
            column_name = self.table_columns[self.edit_col_idx]
            
            self.log_message(f"Executing: [bold green]UPDATE {self.current_table} SET {column_name} = NULL WHERE {self.primary_key_col} = {pk_value}[/bold green]")
            self.db_client.update_cell(self.current_table, self.primary_key_col, pk_value, column_name, None)
            self.refresh_table_view()
        except Exception as e:
            self.log_message(f"[bold red]Error clearing cell:[/bold red] {e}")

    def handle_edit_cell(self, new_value: str):
        if new_value is not None:
            column_name = self.table_columns[self.edit_col_idx]
            # Validate input
            is_valid, err_msg, formatted_val = self.validate_value(column_name, new_value)
            if not is_valid:
                self.push_screen(ErrorModal(err_msg))
                return
                
            try:
                dt = self.query_one("#data-table", DataTable)
                row_data = dt.get_row_at(self.edit_row_idx)
                if not self.primary_key_col:
                    self.log_message("[bold yellow]Cannot update: No primary key detected.[/bold yellow]")
                    return
                pk_index = self.table_columns.index(self.primary_key_col)
                pk_value = row_data[pk_index]
                self.log_message(f"Executing: [bold green]UPDATE {self.current_table} SET {column_name} = '{formatted_val}' WHERE {self.primary_key_col} = {pk_value}[/bold green]")
                self.db_client.update_cell(self.current_table, self.primary_key_col, pk_value, column_name, formatted_val)
                self.refresh_table_view()
            except Exception as e:
                self.log_message(f"[bold red]Error updating cell:[/bold red] {e}")

    async def on_input_submitted(self, event: Input.Submitted):
        if event.input.id == "raw-sql":
            query = event.value.strip()
            if not query: return
            self.log_message(f"Executing Raw SQL: [bold green]{query}[/bold green]")
            try:
                columns, rows = self.db_client.execute_query(query)
                dt = self.query_one("#data-table", DataTable)
                dt.clear(columns=True)
                if columns:
                    dt.add_columns(*columns)
                    for row in rows: dt.add_row(*row)
                else:
                    await self.refresh_table_list()
            except Exception as e:
                self.log_message(f"[bold red]SQL Error:[/bold red] {e}")
            event.input.value = ""

    def refresh_table_view(self):
        data_table = self.query_one("#data-table", DataTable)
        data_table.clear(columns=True)
        self.table_columns = []
        if self.is_schema_view:
            self.log_message(f"Viewing schema for: [bold green]{self.current_table}[/bold green]")
            try:
                schema = self.db_client.get_table_schema(self.current_table)
                self.table_columns = ["Column Name", "Data Type", "Nullable"]
                data_table.add_columns(*self.table_columns)
                for col in schema:
                    data_table.add_row(col['name'], str(col['type']), str(col.get('nullable', True)))
            except Exception as e:
                self.log_message(f"[bold red]Error loading schema:[/bold red] {e}")
        else:
            self.log_message(f"Executing: [bold green]SELECT * FROM {self.current_table} LIMIT 100[/bold green]")
            try:
                self.primary_key_col = self.db_client.get_primary_key(self.current_table)
                columns, rows = self.db_client.get_table_data(self.current_table, limit=100)
                self.table_columns = columns
                data_table.add_columns(*columns)
                for row in rows:
                    data_table.add_row(*row)
            except Exception as e:
                self.log_message(f"[bold red]Error loading data from {self.current_table}:[/bold red] {e}")

    def log_message(self, message: str):
        log_widget = self.query_one("#query-log", RichLog)
        log_widget.write(message)

def main():
    app = DBManagerApp()
    app.run()

if __name__ == "__main__":
    main()
