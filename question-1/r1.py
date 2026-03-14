import pdfplumber
import openpyxl
import pandas as pd
import os
import re

def is_blank_row(row):
    return all(cell is None or str(cell).strip() == '' for cell in row)

def norm_cell(c):
    return '' if c is None else str(c).replace('\n', '').strip()

def get_headers(ws):
    return [cell.value for cell in ws[1]]

def ensure_column(ws, header_name):
    headers = get_headers(ws)
    if header_name in headers:
        return headers.index(header_name) + 1
    col_idx = ws.max_column + 1
    ws.cell(row=1, column=col_idx).value = header_name
    return col_idx

base = os.path.abspath(os.path.join(os.getcwd(), "..", "数据", "特医食品说明书"))
target_table_items = ['能量(kJ)', '脂肪(g)', '碳水化合物(g)', '蛋白质(g)', '钠(mg)', '氯(mg)', '钾(mg)', '磷(mg)']
target_text_items = ['产品类别', '组织状态', '适用人群']

result_table = pd.DataFrame(columns=['注册证号'] + target_table_items)
result_text_table = pd.DataFrame(columns=target_text_items)

#任务1.1

for count, files_name in enumerate(os.listdir(base)):
    print(f"{count}: {files_name}")

    if not files_name.lower().endswith('.pdf'):
        print("  跳过（非 PDF 文件）")
        continue

    pdf = pdfplumber.open(os.path.join(base, files_name))

    combined_rows = []
    header = None
    rows = 0

    file_text = ''

    for page in pdf.pages:
        table = page.extract_table()
        file_text += page.extract_text()

        if not table:
            continue

        cleaned = [r for r in table if not is_blank_row(r)]
        if not cleaned:
            continue

        candidate = [norm_cell(c) for c in cleaned[0]]

        if header is None:
            header = candidate
            rows = len(table)
            combined_rows.append(header)
            combined_rows.extend(table[1:])
        else:
            if len(table) != rows:
                continue

            if table[0] == header:
                combined_rows.extend(table[1:])
            else:
                combined_rows.extend(table)

    print(combined_rows)

    if file_text is not None:
            patterns = [
                r'【产品类别】\s*([^【\n]+)',
                r'【组织状态】\s*([^【\n]+)',
                r'【适用人群】\s*([^【\n]+)'
            ]
            values = []
            for pat in patterns:
                m = re.search(pat, file_text or '')
                values.append(m.group(1).strip() if m else '')
            result_text_table.loc[len(result_text_table)] = values

    combined_df = pd.DataFrame(combined_rows[1:], columns=combined_rows[0])

    combined_df['营养成分'] = combined_df['营养成分'].astype(str).str.replace(r'\s+', '', regex=True)
    combined_df['每100kJ'] = combined_df['每100kJ'].fillna(0)

    series = combined_df.set_index('营养成分')['每100kJ']
    ordered_values = pd.to_numeric(series.reindex(target_table_items), errors='coerce').fillna(0).tolist()

    result = [os.path.splitext(files_name)[0].strip()] + ordered_values

    result_table.loc[len(result_table)] = result
print(result_table)

print("\n蛋白质含量最高：")
max_protein_row = result_table.loc[result_table['蛋白质(g)'].nlargest(3).index]
print(max_protein_row)

result_table.to_excel(os.path.join(base, "result1.xlsx"), index=False)

#任务1.2

wb = openpyxl.load_workbook(os.path.join(base, "result2.xlsx"))
ws = wb.active

col_map = {col_name: ensure_column(ws, col_name) for col_name in result_text_table.columns}

for i, (_, row) in enumerate(result_text_table.iterrows()):
    for col_name, val in row.items():
        ws.cell(row=2 + i, column=col_map[col_name]).value = val

wb.save(os.path.join(base, "result2.xlsx"))

data = pd.read_excel(os.path.join(base, "result2.xlsx"))
wb = openpyxl.load_workbook(os.path.join(base, "result2.xlsx"))
ws = wb.active
print("前五项特医食品：" + "\n" + data.head(6).to_string(index=False))

#任务1.3

crowd_classification = pd.DataFrame(columns=['适用人群类别'])

max_row = ws.max_row
headers = get_headers(ws)

crowd_col_idx = headers.index('适用人群') + 1

for row_idx in range(2, max_row + 1):
    if re.search('婴儿', ws.cell(row=row_idx, column=crowd_col_idx).value or ''):
        crowd_classification.loc[len(crowd_classification)] = ['特医婴配食品']
    else:
        crowd_classification.loc[len(crowd_classification)] = ['1岁以上特医食品']

crowd_class_col = ensure_column(ws, '适用人群类别')
for i, val in enumerate(crowd_classification['适用人群类别']):
    ws.cell(row=2 + i, column=crowd_class_col).value = val

wb.save(os.path.join(base, "result2.xlsx"))

#任务1.4

wb = openpyxl.load_workbook(os.path.join(base, "result2.xlsx"))
ws = wb.active

productions_classification = pd.DataFrame(columns=['产品来源', '登记年份'])

max_row = ws.max_row
headers = get_headers(ws)

reg_col_idx = headers.index('注册证号') + 1

for row_idx in range(2, max_row + 1):
    cell = ws.cell(row=row_idx, column=reg_col_idx)
    reg_num = str(cell.value or '')
    productions_classification.loc[len(productions_classification)] = [
        '国产产品' if reg_num[10:11] == '0' else '进口产品',
        reg_num[6:10]
    ]

source_col = ensure_column(ws, '产品来源')
year_col = ensure_column(ws, '登记年份')

for i, (source, year) in enumerate(zip(productions_classification['产品来源'], productions_classification['登记年份'])):
    ws.cell(row=2 + i, column=source_col).value = source
    ws.cell(row=2 + i, column=year_col).value = year

wb.save(os.path.join(base, "result2.xlsx"))