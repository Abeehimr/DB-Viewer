def parse_varint(database_file):
    cnt = 0
    x = 0
    while cnt <= 9 and True:
        byte = int.from_bytes(database_file.read(1), byteorder="big")
        msb = (byte >> 7) & 0x1
        if cnt == 9:
            x = (x << 8) | byte
            break
        payload = byte & ~(1 << 7)
        x = (x << 7) | payload
        if msb == 0:
            break
        cnt += 1
    return x

def parse_content_based_on_serial(database_file,serial_type):
    if serial_type == 0:
        return None
    elif serial_type == 1:
        return int.from_bytes(database_file.read(1), byteorder="big", signed=True)
    elif serial_type == 2:
        return int.from_bytes(database_file.read(2), byteorder="big", signed=True)
    elif serial_type == 3:
        return int.from_bytes(database_file.read(3), byteorder="big", signed=True)
    elif serial_type == 4:
        return int.from_bytes(database_file.read(4), byteorder="big", signed=True)
    elif serial_type == 5:
        return int.from_bytes(database_file.read(6), byteorder="big", signed=True)
    elif serial_type == 6:
        return int.from_bytes(database_file.read(8), byteorder="big", signed=True)
    elif serial_type == 7:
        return float.fromhex(database_file.read(8).hex())
    elif serial_type == 8:
        return 0
    elif serial_type == 9:
        return 1
    elif serial_type == 10 or serial_type == 11:
        return None
    elif serial_type >= 12 and serial_type % 2 == 0:
        length = (serial_type - 12) // 2
        return database_file.read(length).decode("utf-8")
    elif serial_type >= 13 and serial_type & 0x1:
        length = (serial_type - 13) // 2
        return database_file.read(length).decode("utf-8")