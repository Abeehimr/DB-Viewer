def get_page_size(database_file) -> int:
    database_file.seek(16)
    out = int.from_bytes(database_file.read(2), byteorder="big")
    return out if out > 1 else 65536

def get_page_offset(database_file,page_no):
    if page_no < 1:
        raise ValueError(f"Invalid page number: {page_no}")
    page_size = get_page_size(database_file)
    return page_size * (page_no - 1)

