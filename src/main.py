import sys

from .page_utils import get_page_offset, get_page_size
from .search_functions import get_records, get_record_by_rowid, get_rowids_by_key, count_records
from .sql_parsers import create_table_parser, create_index_parser, sql_command_parser

SEP = " | "


def _run_command(database_file_path: str, command: str) -> None:
    if command == ".dbinfo":
        with open(database_file_path, "rb") as database_file:
            page_size = get_page_size(database_file)
            database_file.seek(103)
            no_of_tables = int.from_bytes(database_file.read(2), byteorder="big")
            print(f"number of tables: {no_of_tables}")

    elif command == ".tables":
        with open(database_file_path, "rb") as database_file:
            print(*["ID", "TYPE", "NAME"], sep=SEP)
            print(*["----"] * 3, sep=SEP)
            for record in get_records(database_file, 100, True):
                print(*[record.rowid, record.content[0].value, record.content[2].value], sep=SEP)

    elif command.upper().startswith("SELECT COUNT(*)"):
        table_name = command.split()[-1]
        with open(database_file_path, "rb") as database_file:
            page_no = -1
            for record in get_records(database_file, 100, True):
                if record.content[2].value == table_name:
                    page_no = record.content[3].value
                    break

            if page_no == -1:
                raise ValueError(f"No table of name: {table_name} exists")

            no_of_records = count_records(database_file, get_page_offset(database_file, page_no))
            print(no_of_records)

    elif command.upper().startswith("SELECT"):
        parsed = sql_command_parser(command)

        table_name = parsed["table"]
        column_names = parsed["columns"]
        where_conditions = parsed["where_conditions"]

        with open(database_file_path, "rb") as database_file:
            page_no = -1
            for record in get_records(database_file, 100, Schema_page=True):
                if record.content[0].value == "table" and record.content[2].value == table_name:
                    page_no = record.content[3].value
                    create_table_sql = record.content[4].value
                    break

            if page_no == -1:
                raise ValueError(f"No table of name: {table_name} exists")

            schema_info = create_table_parser(create_table_sql)
            column_to_index_map = {
                name: idx for idx, name in enumerate(schema_info["column_names"])
            }

            index_column = schema_info["primary_key_index"]

            list_of_indexes = list(range(len(column_to_index_map))) if column_names == ["*"] else [
                column_to_index_map[name] for name in column_names if name in column_to_index_map
            ]
            list_of_indexes.sort()

            where_clause_column_index = -1
            where_clause_value = None
            where_clause_column_name = None
            if parsed["has_where"]:
                col, op, val = where_conditions[0]  # Currently supports only first condition
                if op == "=":
                    where_clause_column_index = column_to_index_map[col]
                    where_clause_column_name = col
                    col_type = schema_info["column_types"][where_clause_column_index]
                    if col_type.lower().startswith("int"):
                        try:
                            val = int(val)
                        except ValueError as exc:
                            raise ValueError(f"Invalid integer value for column '{col}': {val}") from exc
                    where_clause_value = val

            index_found = False
            index_page_no = -1

            if where_clause_column_index == index_column:
                index_found = True
                index_page_no = -2
            else:
                for record in get_records(database_file, 100, Schema_page=True):
                    if record.content[0].value == "index" and record.content[2].value == table_name:
                        index_sql = record.content[4].value
                        index_info = create_index_parser(index_sql)
                        if index_info["column_name"] == where_clause_column_name:
                            index_found = True
                            index_page_no = record.content[3].value
                            break

            print(*[schema_info["column_names"][i] for i in list_of_indexes], sep=SEP)
            print(*["----"] * len(list_of_indexes), sep=SEP)

            if index_found and index_page_no != -1:
                if index_page_no == -2:
                    record = get_record_by_rowid(
                        database_file,
                        get_page_offset(database_file, page_no),
                        int(where_clause_value),
                    )
                    if record:
                        row = [
                            str(record.content[i].value) if i != index_column else str(record.rowid)
                            for i in list_of_indexes
                        ]
                        print(*row, sep=SEP)
                else:
                    for rowid in get_rowids_by_key(
                        database_file,
                        get_page_offset(database_file, index_page_no),
                        where_clause_value,
                    ):
                        record = get_record_by_rowid(
                            database_file,
                            get_page_offset(database_file, page_no),
                            rowid,
                        )
                        if record:
                            row = [
                                str(record.content[i].value) if i != index_column else str(record.rowid)
                                for i in list_of_indexes
                            ]
                            print(*row, sep=SEP)

            else:
                for record in get_records(database_file, get_page_offset(database_file, page_no)):
                    if (
                        where_clause_column_index > -1
                        and record.content[where_clause_column_index].value != where_clause_value
                    ):
                        continue
                    row = [
                        str(record.content[i].value) if i != index_column else str(record.rowid)
                        for i in list_of_indexes
                    ]
                    print(*row, sep=SEP)

    else:
        print(f"Invalid command: {command}")


def create_app():
    def run(argv=None) -> None:
        if argv is None:
            argv = sys.argv
        if len(argv) < 3:
            raise ValueError("Usage: <database_file_path> <command>")

        database_file_path = argv[1]
        command = argv[2]
        _run_command(database_file_path, command)

    return run
