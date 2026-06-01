
from .page_utils import get_page_offset, get_page_size
from .parsers import parse_content_based_on_serial, parse_varint
from .data_classes import Page_Header, Content, Cell, Record


def get_records(database_file,root_page_offset, Schema_page = False):
    page_header = Page_Header(database_file,root_page_offset)
    if Schema_page: root_page_offset = 0
    if page_header.type == 13:
        for offset in page_header.cell_pointer_array:
            yield Cell(database_file,offset+root_page_offset,page_header.type).record
    elif page_header.type == 5:
        for offset in page_header.cell_pointer_array:
            cell = Cell(database_file,offset + root_page_offset, page_header.type)
            if cell.left_child_page > 0:
                yield from get_records(database_file,get_page_offset(database_file,cell.left_child_page))
        if page_header.rightmost_pointer > 0:
            yield from get_records(database_file,get_page_offset(database_file,page_header.rightmost_pointer))

def count_records(database_file,root_page_offset):
    page_header = Page_Header(database_file,root_page_offset)
    if page_header.type == 13:
        return page_header.no_of_cells
    elif page_header.type == 5:
        out = 0
        for offset in page_header.cell_pointer_array:
            cell = Cell(database_file,offset + root_page_offset, page_header.type)
            if cell.left_child_page > 0:
                out += count_records(database_file,get_page_offset(database_file,cell.left_child_page))
        if page_header.rightmost_pointer > 0:
            out += count_records(database_file,get_page_offset(database_file,page_header.rightmost_pointer))
        return out
    else:
        return 0

def get_rowids_by_key(database_file,root_page_offset, key):
    page_header = Page_Header(database_file,root_page_offset)
    # can be either leaf or internal
    if page_header.type == 10:
        for offset in page_header.cell_pointer_array:
            cell = Cell(database_file,offset + root_page_offset, page_header.type)
            if cell.record.content[0].value == key:
                #print('I AM LEAF')
                yield cell.record.content[1].value


    elif page_header.type == 2:
        for offset in page_header.cell_pointer_array:
            cell = Cell(database_file,offset + root_page_offset, page_header.type)
            if cell.record.content[0].value == key:
                #print('I AM INTERNAL')
                yield cell.record.content[1].value
            if cell.left_child_page > 0 and key <= cell.record.content[0].value:
                #print(f"Going left to page offset: {get_page_offset(cell.left_child_page)}")
                yield from get_rowids_by_key(database_file,get_page_offset(database_file,cell.left_child_page),key)
                if cell.record.content[0].value > key:
                    break

        if page_header.rightmost_pointer > 0 and cell.record.content[0].value <= key:
            #print(f"Going right to page offset: {get_page_offset(page_header.rightmost_pointer)}")
            yield from get_rowids_by_key(database_file,get_page_offset(database_file,page_header.rightmost_pointer),key)
   
def get_record_by_rowid(database_file,root_page_offset, rowid):
    #print(f"Searching for key: {key} in page offset: {root_page_offset}")
    # goal: yield Records
    page_header = Page_Header(database_file,root_page_offset)
    # can be either leaf or internal

    if page_header.type == 13:
        for offset in page_header.cell_pointer_array:
            cell = Cell(database_file,offset + root_page_offset, page_header.type)
            if cell.rowid == rowid:
                #print('I AM LEAF')
                return cell.record
                
    elif page_header.type == 5:
        for offset in page_header.cell_pointer_array:
            cell = Cell(database_file,offset + root_page_offset, page_header.type)
            
            if cell.left_child_page > 0 and rowid <= cell.rowid:
                return get_record_by_rowid(database_file,get_page_offset(database_file,cell.left_child_page),rowid)
              
        return get_record_by_rowid(database_file,get_page_offset(database_file,page_header.rightmost_pointer),rowid)