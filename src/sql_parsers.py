def create_table_parser(create_sql):
    create_sql = create_sql.strip().strip(";")
    columns_str = create_sql.split("(", 1)[1].rsplit(")", 1)[0]
    column_defs = [col.strip() for col in columns_str.split(",")]

    column_names = []
    column_types = []
    primary_key_index = -1

    for i, col_def in enumerate(column_defs):
        parts = col_def.strip().split()
        name = parts[0]
        col_type = parts[1] if len(parts) > 1 else ""

        column_names.append(name)
        column_types.append(col_type)

        if "primary" in col_def.lower():
            primary_key_index = i

    return {
        "column_names": column_names,
        "column_types": column_types,
        "primary_key_index": primary_key_index
    }

def create_index_parser(index_sql):
    index_sql = index_sql.strip().strip(";")
    column_name = index_sql.split("(", 1)[1].split(")")[0].strip()
    return {
        "column_name": column_name
    }

def sql_command_parser(command):
    command = list(command)
    do_up = True
    for i, v in enumerate(command):
        if v == "'":
            do_up = not do_up
        if do_up and 'A' <= v <= 'Z':
            command[i] = chr(ord(v) | 32)
    command = ''.join(command)

    parsed = {
        "columns": [],
        "table": None,
        "has_where": False,
        "where_conditions": []
    }

    select_part = command.split("select")[1].split("from")[0].strip()
    parsed["columns"] = [col.strip() for col in select_part.split(",")]

    after_from = command.split("from")[1]
    if "where" in after_from:
        table_name = after_from.split("where")[0].strip()
        parsed["table"] = table_name

        where_clause = after_from.split("where")[1].strip()
        if "=" in where_clause:
            key, value = where_clause.split("=", 1)
            parsed["has_where"] = True
            parsed["where_conditions"].append((key.strip(), "=", value.strip().strip("'")))
    else:
        parsed["table"] = after_from.strip()

    return parsed
