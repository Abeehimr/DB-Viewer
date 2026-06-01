from .page_utils import get_page_offset, get_page_size
from .parsers import parse_content_based_on_serial, parse_varint

class Content:
    def __init__(self, serial_type, value):
        self.serial_type = serial_type
        self.value = value

    def __repr__(self):
        return f"type: {self.serial_type} value: {self.value}"

class Record:
    def __init__(self,database_file,rowid=-1):
        self.rowid = rowid
        self.content = []
        self.database_file = database_file
        self.offset = self.database_file.tell()

    def parse_record(self):
        self.database_file.seek(self.offset)
        start = self.database_file.tell()
        header_size = parse_varint(self.database_file)

        serial_types = []
        while self.database_file.tell() < start + header_size:
            serial_type = parse_varint(self.database_file)
            serial_types.append(serial_type)
        for stype in serial_types:
            self.content.append(Content(stype,parse_content_based_on_serial(self.database_file,stype)))



    def __repr__(self):
        return f"Record(rowid={self.rowid}, content={self.content})"

class Cell:
    def __init__(self,database_file,offset,table_type):
        self.offset = offset
        self.table_type = table_type
        self.database_file = database_file
        self.database_file.seek(offset)
        self.record_parsed = False
        if table_type == 13:
            self.record_size = parse_varint(self.database_file)
            self.rowid = parse_varint(self.database_file)
            self._record = Record(self.database_file,self.rowid)
            self._record.parse_record()
        elif table_type == 5:
            self.left_child_page = int.from_bytes(self.database_file.read(4),"big")
            self.rowid = parse_varint(self.database_file)
        elif self.table_type == 2:
            self.left_child_page = int.from_bytes(self.database_file.read(4),"big")
            self.record_size = parse_varint(self.database_file)
            self._record = Record(self.database_file)
            self._record.parse_record()
        elif self.table_type == 10:
            self.record_size = parse_varint(self.database_file)
            self._record = Record(self.database_file)
            self._record.parse_record()
        else:
            raise ValueError(f"Invalid table type: {table_type}")

        #self.show()
    @property
    def record(self):
        if not self.record_parsed:
            self._record.parse_record()
            self.record_parsed = True
        return self._record


    def show(self):
        print(f"SHOWING CELL AT OFFSET {self.offset}")
        if self.table_type == 13:
            print(self.record_size)
            print(self.rowid)
            print(self.record)
        elif self.table_type == 5:
            print(self.left_child_page)
            print(self.rowid)
        elif self.table_type == 2:
            print(self.left_child_page)
            print(self.record)
        elif self.table_type == 10:
            print(self.record_size)
            print(self.record)
        
class Page_Header:
    def __init__(self,database_file,offset):
        #print("Seeking to offset:", offset)
        self.database_file = database_file
        self.database_file.seek(offset)
        self.offset = offset
        self.type = int.from_bytes(self.database_file.read(1),"big")
        self.freeblock_offset = int.from_bytes(self.database_file.read(2),"big")
        self.no_of_cells = int.from_bytes(self.database_file.read(2),"big")
        self.content_area_offset = int.from_bytes(self.database_file.read(2),"big")
        self.no_of_fragmented_free_bytes = int.from_bytes(self.database_file.read(1),"big")
        if self.type == 5 or self.type == 2: # internal table page
            self.rightmost_pointer = int.from_bytes(self.database_file.read(4),"big")
        else:
            self.rightmost_pointer = None
        self.cell_pointer_array = [int.from_bytes(self.database_file.read(2),"big") for _ in range(self.no_of_cells)]

        #self.show()

    def show(self):
        print("SHOWING A PAGE AT OFFSET:")
        print(self.offset)
        print(self.type)
        print(self.freeblock_offset)
        print(self.no_of_cells)
        print(self.content_area_offset)
        print(self.no_of_fragmented_free_bytes)
        print(self.rightmost_pointer)
        print(self.cell_pointer_array)