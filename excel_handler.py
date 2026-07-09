import openpyxl
from openpyxl.utils import get_column_letter
from copy import copy
import pandas as pd
import os
import shutil

EXCEL_FILE = "hitung_se_2026.xlsx"

def safe_float(val, default=0.0):
    """Safely convert any value to float, removing currency/formatting marks."""
    if val is None:
        return default
    if isinstance(val, (int, float)):
        return float(val)
    try:
        cleaned = str(val).replace('Rp', '').replace('rp', '').replace(' ', '')
        cleaned = cleaned.replace('.', '').replace(',', '') # remove formatting
        if '.' in str(val) or ',' in str(val):
            val_str = str(val).strip()
            if ',' in val_str and '.' in val_str:
                parts = val_str.split('.')
                cleaned = parts[0].replace(',', '') + '.' + parts[1]
        return float(cleaned)
    except Exception:
        try:
            return float(val)
        except Exception:
            return default

def parse_electricity(val):
    """Extracts electricity numeric value from format like '450 / 100,000' or raw number."""
    if val is None:
        return 0.0
    val_str = str(val).strip()
    if '/' in val_str:
        parts = val_str.split('/')
        return safe_float(parts[-1])
    return safe_float(val_str)

def copy_cell_style(src_cell, tgt_cell):
    """Copies font, border, fill, number format, and alignment from src to tgt."""
    if src_cell.has_style:
        tgt_cell.font = copy(src_cell.font)
        tgt_cell.border = copy(src_cell.border)
        tgt_cell.fill = copy(src_cell.fill)
        tgt_cell.number_format = copy(src_cell.number_format)
        tgt_cell.protection = copy(src_cell.protection)
        tgt_cell.alignment = copy(src_cell.alignment)

def get_existing_data():
    """Reads Sheet2 to show existing data in the dashboard."""
    if not os.path.exists(EXCEL_FILE):
        return pd.DataFrame()
    
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
    if 'Sheet2' not in wb.sheetnames:
        return pd.DataFrame()
    
    ws = wb['Sheet2']
    
    raw_headers = []
    for c in range(1, ws.max_column + 1):
        raw_headers.append(ws.cell(row=4, column=c).value)
        
    # Ensure unique headers
    seen = {}
    headers = []
    for i, h in enumerate(raw_headers):
        h_str = str(h) if h is not None else f"Unnamed_{i+1}"
        if h_str in seen:
            seen[h_str] += 1
            headers.append(f"{h_str}_{seen[h_str]}")
        else:
            seen[h_str] = 0
            headers.append(h_str)
            
    data = []
    for r in range(5, ws.max_row + 1):
        row_vals = []
        for c in range(1, ws.max_column + 1):
            row_vals.append(ws.cell(row=r, column=c).value)
        if any(v is not None for v in row_vals):
            data.append(row_vals)
            
    df = pd.DataFrame(data, columns=headers)
    return df

def save_new_citizen(data):
    """
    Appends a new citizen's data to Sheet2 (before Starget) and Sheet3.
    """
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=False)
    
    ws2 = wb['Sheet2']
    starget_row = None
    for r in range(5, ws2.max_row + 1):
        if ws2.cell(row=r, column=1).value == "Starget":
            starget_row = r
            break
            
    if starget_row is None:
        starget_row = ws2.max_row + 1
        
    ws2.insert_rows(starget_row)
    new_row = starget_row
    
    ref_row = new_row - 1
    for c in range(1, 21):
        src = ws2.cell(row=ref_row, column=c)
        tgt = ws2.cell(row=new_row, column=c)
        copy_cell_style(src, tgt)
        
    ws2.cell(row=new_row, column=1, value=data["nama"])
    ws2.cell(row=new_row, column=2, value=data["usaha"])
    ws2.cell(row=new_row, column=3, value=data["listrik_sebulan"])
    ws2.cell(row=new_row, column=4, value=data["id_listrik"])
    ws2.cell(row=new_row, column=5, value=safe_float(data["pulsa_internet"]))
    ws2.cell(row=new_row, column=6, value=safe_float(data["makan_seminggu"]))
    ws2.cell(row=new_row, column=7, value=safe_float(data["non_makanan_sebulan"]))
    ws2.cell(row=new_row, column=8, value=safe_float(data["non_makanan_setahun"]))
    ws2.cell(row=new_row, column=9, value=f"=F{new_row}*30/7+G{new_row}+H{new_row}/12")
    ws2.cell(row=new_row, column=10, value=safe_float(data["art"]))
    ws2.cell(row=new_row, column=11, value=f"=I{new_row}/J{new_row}")
    
    ud = data.get("usaha_details", {})
    tipe = ud.get("tipe", "Other")
    
    if tipe in ["Dagang", "Pertanian", "Brilink"]:
        ws2.cell(row=new_row, column=12, value=safe_float(ud.get("upah")))
        ws2.cell(row=new_row, column=13, value=safe_float(ud.get("b_produksi")))
        ws2.cell(row=new_row, column=14, value=safe_float(ud.get("kulakan")))
        ws2.cell(row=new_row, column=15, value=safe_float(ud.get("b_operasional")))
        ws2.cell(row=new_row, column=16, value=safe_float(ud.get("b_non_operasional")))
        ws2.cell(row=new_row, column=17, value=f"=SUM(L{new_row}:P{new_row})")
        ws2.cell(row=new_row, column=18, value=safe_float(ud.get("pendapatan")))
        ws2.cell(row=new_row, column=19, value=f"=T{new_row}/12")
        ws2.cell(row=new_row, column=20, value=f"=R{new_row}-Q{new_row}")
    else:
        ws2.cell(row=new_row, column=12, value=None)
        ws2.cell(row=new_row, column=13, value=None)
        ws2.cell(row=new_row, column=14, value=None)
        ws2.cell(row=new_row, column=15, value=None)
        ws2.cell(row=new_row, column=16, value=None)
        ws2.cell(row=new_row, column=17, value=None)
        ws2.cell(row=new_row, column=18, value=None)
        ws2.cell(row=new_row, column=19, value=safe_float(data["total_pendapatan_bulanan"]))
        ws2.cell(row=new_row, column=20, value=None)

    ws3 = wb['Sheet3']
    new_col = ws3.max_column + 1
    new_col_letter = get_column_letter(new_col)
    ref_col = new_col - 1
    
    for r in range(1, 40):
        src = ws3.cell(row=r, column=ref_col)
        tgt = ws3.cell(row=r, column=new_col)
        copy_cell_style(src, tgt)
        
    ws3.cell(row=1, column=new_col, value=data["nama"])
    ws3.cell(row=2, column=new_col, value=data["usaha"])
    ws3.cell(row=3, column=new_col, value=parse_electricity(data["listrik_sebulan"]))
    ws3.cell(row=4, column=new_col, value=safe_float(data["pulsa_internet"]))
    ws3.cell(row=5, column=new_col, value=safe_float(data["makan_seminggu"]))
    ws3.cell(row=6, column=new_col, value=safe_float(data["non_makanan_sebulan"]))
    ws3.cell(row=7, column=new_col, value=safe_float(data["non_makanan_setahun"]))
    ws3.cell(row=8, column=new_col, value=safe_float(data["total_pendapatan_bulanan"]))
    ws3.cell(row=9, column=new_col, value=f"={new_col_letter}5*30/7+{new_col_letter}6+{new_col_letter}7/12")
    ws3.cell(row=10, column=new_col, value=f"={new_col_letter}8-{new_col_letter}9")
    ws3.cell(row=11, column=new_col, value=safe_float(data["art"]))
    ws3.cell(row=12, column=new_col, value=f"={new_col_letter}10/{new_col_letter}11")
    
    if tipe in ["Dagang", "Pertanian", "Brilink"]:
        ws3.cell(row=15, column=new_col, value=safe_float(ud.get("upah")))
        ws3.cell(row=16, column=new_col, value=safe_float(ud.get("b_produksi")))
        ws3.cell(row=17, column=new_col, value=safe_float(ud.get("kulakan")))
        ws3.cell(row=18, column=new_col, value=safe_float(ud.get("b_operasional")))
        ws3.cell(row=19, column=new_col, value=safe_float(ud.get("b_non_operasional")))
        ws3.cell(row=20, column=new_col, value=f"=SUM({new_col_letter}15:{new_col_letter}19)")
        ws3.cell(row=22, column=new_col, value=safe_float(ud.get("pendapatan")))
        ws3.cell(row=23, column=new_col, value=f"={new_col_letter}22-{new_col_letter}20")
        ws3.cell(row=24, column=new_col, value=f"={new_col_letter}23/12")
        ws3.cell(row=26, column=new_col, value=safe_float(data["total_pendapatan_bulanan"]))
    else:
        ws3.cell(row=15, column=new_col, value=None)
        ws3.cell(row=16, column=new_col, value=None)
        ws3.cell(row=17, column=new_col, value=None)
        ws3.cell(row=18, column=new_col, value=None)
        ws3.cell(row=19, column=new_col, value=None)
        ws3.cell(row=20, column=new_col, value=None)
        ws3.cell(row=22, column=new_col, value=None)
        ws3.cell(row=23, column=new_col, value=None)
        ws3.cell(row=24, column=new_col, value=None)
        ws3.cell(row=26, column=new_col, value=safe_float(data["total_pendapatan_bulanan"]))

    wb.save(EXCEL_FILE)

def generate_citizen_excel(data):
    """
    Creates a copy of the template Excel, clears all other example rows/columns,
    and fills the template with ONLY this citizen's details in Sheet1, Sheet2, and Sheet3.
    """
    output_filename = f"Sensus_Ekonomi_2026_{data['nama'].replace(' ', '_')}.xlsx"
    # Use the original backup template to guarantee a clean starting point
    template_src = "hitung_se_2026_template.xlsx" if os.path.exists("hitung_se_2026_template.xlsx") else EXCEL_FILE
    shutil.copy(template_src, output_filename)
    
    wb = openpyxl.load_workbook(output_filename, data_only=False)
    
    # 1. Update Sheet2: Clear rows 6 onwards, overwrite Row 5 (first data slot)
    ws2 = wb['Sheet2']
    # Clear all cells from row 5 to max_row
    max_r = ws2.max_row
    for r in range(5, max_r + 1):
        for c in range(1, 21):
            ws2.cell(row=r, column=c).value = None
            
    # Write citizen data to Row 5
    ws2.cell(row=5, column=1, value=data["nama"])
    ws2.cell(row=5, column=2, value=data["usaha"])
    ws2.cell(row=5, column=3, value=data["listrik_sebulan"])
    ws2.cell(row=5, column=4, value=data["id_listrik"])
    ws2.cell(row=5, column=5, value=safe_float(data["pulsa_internet"]))
    ws2.cell(row=5, column=6, value=safe_float(data["makan_seminggu"]))
    ws2.cell(row=5, column=7, value=safe_float(data["non_makanan_sebulan"]))
    ws2.cell(row=5, column=8, value=safe_float(data["non_makanan_setahun"]))
    ws2.cell(row=5, column=9, value="=F5*30/7+G5+H5/12")
    ws2.cell(row=5, column=10, value=safe_float(data["art"]))
    ws2.cell(row=5, column=11, value="=I5/J5")
    
    ud = data.get("usaha_details", {})
    tipe = ud.get("tipe", "Other")
    
    if tipe in ["Dagang", "Pertanian", "Brilink"]:
        ws2.cell(row=5, column=12, value=safe_float(ud.get("upah")))
        ws2.cell(row=5, column=13, value=safe_float(ud.get("b_produksi")))
        ws2.cell(row=5, column=14, value=safe_float(ud.get("kulakan")))
        ws2.cell(row=5, column=15, value=safe_float(ud.get("b_operasional")))
        ws2.cell(row=5, column=16, value=safe_float(ud.get("b_non_operasional")))
        ws2.cell(row=5, column=17, value="=SUM(L5:P5)")
        ws2.cell(row=5, column=18, value=safe_float(ud.get("pendapatan")))
        ws2.cell(row=5, column=19, value="=T5/12")
        ws2.cell(row=5, column=20, value="=R5-Q5")
    else:
        ws2.cell(row=5, column=19, value=safe_float(data["total_pendapatan_bulanan"]))
        
    # 2. Update Sheet3: Clear cols C onwards, overwrite Col B (first data slot)
    ws3 = wb['Sheet3']
    max_c = ws3.max_column
    for c in range(2, max_c + 1):
        for r in range(1, 40):
            ws3.cell(row=r, column=c).value = None
            
    # Write citizen data to Column B (Col index 2)
    ws3.cell(row=1, column=2, value=data["nama"])
    ws3.cell(row=2, column=2, value=data["usaha"])
    ws3.cell(row=3, column=2, value=parse_electricity(data["listrik_sebulan"]))
    ws3.cell(row=4, column=2, value=safe_float(data["pulsa_internet"]))
    ws3.cell(row=5, column=2, value=safe_float(data["makan_seminggu"]))
    ws3.cell(row=6, column=2, value=safe_float(data["non_makanan_sebulan"]))
    ws3.cell(row=7, column=2, value=safe_float(data["non_makanan_setahun"]))
    ws3.cell(row=8, column=2, value=safe_float(data["total_pendapatan_bulanan"]))
    ws3.cell(row=9, column=2, value="=B5*30/7+B6+B7/12")
    ws3.cell(row=10, column=2, value="=B8-B9")
    ws3.cell(row=11, column=2, value=safe_float(data["art"]))
    ws3.cell(row=12, column=2, value="=B10/B11")
    
    if tipe in ["Dagang", "Pertanian", "Brilink"]:
        ws3.cell(row=15, column=2, value=safe_float(ud.get("upah")))
        ws3.cell(row=16, column=2, value=safe_float(ud.get("b_produksi")))
        ws3.cell(row=17, column=2, value=safe_float(ud.get("kulakan")))
        ws3.cell(row=18, column=2, value=safe_float(ud.get("b_operasional")))
        ws3.cell(row=19, column=2, value=safe_float(ud.get("b_non_operasional")))
        ws3.cell(row=20, column=2, value="=SUM(B15:B19)")
        ws3.cell(row=22, column=2, value=safe_float(ud.get("pendapatan")))
        ws3.cell(row=23, column=2, value="=B22-B20")
        ws3.cell(row=24, column=2, value="=B23/12")
        ws3.cell(row=26, column=2, value=safe_float(data["total_pendapatan_bulanan"]))
    else:
        ws3.cell(row=26, column=2, value=safe_float(data["total_pendapatan_bulanan"]))
        
    # 3. Update Sheet1: Clear all template business inputs, write citizen inputs
    ws1 = wb['Sheet1']
    
    clear_cells = [
        # Dagang
        "G3", "F6", "G11", "G12", "C6", "C7", "C8", "C9", "C10", "C14", "C15",
        # Pertanian
        "G23", "F25", "G30", "G31", "C25", "C26", "C27", "C28", "C32", "C33",
        # Brilink
        "B50", "B51", "B52", "C53", "F50", "F51", "H50", "D57", "E57", "G57", "H57",
        # Hitung Cek
        "I64", "I65", "I68", "I69", "E65", "B66", "B67", "B68", "B69"
    ]
    for coord in clear_cells:
        ws1[coord] = None
        
    # Write inputs based on active business type
    if tipe == "Dagang":
        ws1["G3"] = safe_float(data["art"])
        ws1["F6"] = safe_float(data["makan_seminggu"]) / 7.0
        ws1["G11"] = safe_float(data["non_makanan_sebulan"])
        ws1["G12"] = safe_float(data["non_makanan_setahun"])
        ws1["C6"] = safe_float(ud.get("upah")) / 360.0
        ws1["C7"] = safe_float(ud.get("b_produksi")) / 360.0
        ws1["C8"] = safe_float(ud.get("kulakan")) / 360.0
        ws1["C9"] = safe_float(ud.get("b_operasional")) / 360.0
        ws1["C10"] = safe_float(ud.get("b_non_operasional")) / 360.0
        ws1["C14"] = safe_float(ud.get("pendapatan")) / 360.0
    elif tipe == "Pertanian":
        ws1["G23"] = safe_float(data["art"])
        ws1["F25"] = safe_float(data["makan_seminggu"]) / 7.0
        ws1["G30"] = safe_float(data["non_makanan_sebulan"])
        ws1["G31"] = safe_float(data["non_makanan_setahun"])
        ws1["C25"] = safe_float(ud.get("upah")) / 3.0
        ws1["C26"] = safe_float(ud.get("b_produksi")) / 3.0
        ws1["C27"] = safe_float(ud.get("b_operasional")) / 3.0
        ws1["C28"] = safe_float(ud.get("b_non_operasional")) / 3.0
        ws1["C32"] = safe_float(ud.get("pendapatan")) / 3.0
    elif tipe == "Brilink":
        ws1["B50"] = safe_float(ud.get("kulakan"))
        
    wb.save(output_filename)
    return output_filename
