# DB Viewer

A small SQLite database file parser that can inspect the schema table and execute a limited subset of SQL queries directly against the file.

## Features

- Read basic database metadata via `.dbinfo`.
- List tables and indexes via `.tables`.
- Run `SELECT` queries with a single `WHERE` equality filter.
- Support for `SELECT COUNT(*)`.

## Project Layout

- `src/` Python source files
- `db/` Sample database files
- `sqlite_format_reference.txt` SQLite file format reference used while implementing the parser

## Requirements

- Python 3.10+ (earlier versions may work, but are untested)

## Usage

Run the CLI by passing a database file path and a command:
## Example commands:
```bash
python3 src/main.py db/sample.db .dbinfo
python3 src/main.py db/sample.db .tables
python3 src/main.py db/sample.db "SELECT COUNT(*) FROM apples"
python3 src/main.py db/companies.db "SELECT id,name FROM companies"
python3 src/main.py db/sample.db "SELECT name, color FROM apples WHERE color = 'Yellow'"
python3 src/main.py db/superheroes.db "SELECT id, name FROM superheroes WHERE eye_color = 'Pink Eyes'"
python3 src/main.py db/companies.db "SELECT id, name FROM companies WHERE country = 'eritrea'"
```

## SQL Support Notes

- `SELECT` columns and `FROM` a single table.
- `WHERE` supports a single `=` condition.
- String values must be quoted with single quotes.
- Only the first `WHERE` condition is currently used.

## SQLite Format Notes (from reference)

These details are summarized from `sqlite_format_reference.txt`:

- SQLite files start with a 100-byte file header, and page 1 starts at offset 100.
- Page size is stored at bytes 16-17 of the file header (big-endian).
- Table b-tree leaf pages use type `0x0D`, interior table pages use type `0x05`.
- Index b-tree leaf pages use type `0x0A`, interior index pages use type `0x02`.
- Table leaf cells store: record size (varint), rowid (varint), and a record payload.
- Record headers contain serial types that define the data type and length of each column.
- Serial types map to NULL, integers, floats, blobs, and UTF-8 text values.

## Limitations

- This is not a full SQL engine and does not implement joins or complex predicates.
- Only a subset of SQLite file formats are parsed, focused on table and index b-trees.
