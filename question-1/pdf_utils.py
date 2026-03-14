import pdfplumber
import re

def clean_text(text):
    """Clean extracted text: remove extra whitespace."""
    if not text:
        return ""
    return re.sub(r'\s+', '', text).strip()

def extract_nutrition_from_pdf(pdf_path):
    """
    Extract nutrition data for specific columns from the PDF.
    Target columns: 能量, 脂肪, 碳水化合物, 蛋白质, 钠, 氯, 钾, 磷
    Value source: '每100kJ' column.
    """
    target_nutrients = ['能量', '脂肪', '碳水化合物', '蛋白质', '钠', '氯', '钾', '磷']
    nutrition_data = {k: 0 for k in target_nutrients} # Default to 0
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                # Check if table looks like nutrition table
                # Strategy: Flatten table to string and check keywords
                table_str = str(table)
                if '项目' in table_str or '营养成分' in table_str:
                    # Find column index for '每100kJ' or '100kJ'
                    kj_col_idx = -1
                    item_col_idx = -1
                    
                    # Iterate rows to find header
                    header_found = False
                    for row_idx, row in enumerate(table):
                        cleaned_row = [clean_text(cell) if cell else "" for cell in row]
                        
                        if not header_found:
                            # Try to identify header row
                            for idx, cell_text in enumerate(cleaned_row):
                                if '100kJ' in cell_text or '每100kJ' in cell_text:
                                    kj_col_idx = idx
                                if '项目' in cell_text or '营养成分' in cell_text:
                                    item_col_idx = idx
                            
                            # Ensure we found both and they are in different columns
                            if kj_col_idx != -1 and item_col_idx != -1 and kj_col_idx != item_col_idx:
                                header_found = True
                                continue # processing data rows now
                        
                        if header_found and item_col_idx != -1:
                            item_name = cleaned_row[item_col_idx]
                            # Match item name to target_nutrients
                            for nutrient in target_nutrients:
                                # Fuzzy match logic can be improved
                                if nutrient in item_name:
                                    val_str = cleaned_row[kj_col_idx]
                                    # Extract number from value (e.g., "1.2 g" -> 1.2)
                                    val_match = re.search(r'[\d\.]+', val_str)
                                    if val_match:
                                        try:
                                            # Special handling for energy (often integer)
                                            val = float(val_match.group())
                                            nutrition_data[nutrient] = val
                                        except ValueError:
                                            pass
                    if header_found:
                        break # Stop after processing the nutrition table
            if any(nutrition_data.values()): # If we found something, stop searching pages
                break
                
    return nutrition_data

def extract_basic_info_from_pdf(pdf_path):
    """
    Extract Product Category, Tissue State, Target Population.
    Keywords: 【产品类别】、【组织状态】、【适用人群】 or similar variants.
    """
    info = {
        '产品类别': '',
        '组织状态': '',
        '适用人群': ''
    }
    
    # regex patterns for keys
    patterns = {
        '产品类别': [r'【产品类别】', r'产品类别[:：]'],
        '组织状态': [r'【组织状态】', r'组织状态[:：]'],
        '适用人群': [r'【适用人群】', r'适用人群[:：]']
    }
    
    text_content = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text_content += page.extract_text() or ""
    
    # Normalize text for easier searching (remove newlines in weird places?)
    # But newlines help identify end of value. 
    # Let's try line-by-line or scanning.
    
    lines = text_content.split('\n')
    for i, line in enumerate(lines):
        line = line.strip()
        for key, regex_list in patterns.items():
            if info[key]: continue # already found
            
            for pattern in regex_list:
                match = re.search(pattern, line)
                if match:
                    # Extract value: everything after the match
                    val = line[match.end():].strip()
                    
                    # Fix: If the value contains another key (e.g. "粉状【适用人群】..."), truncate it.
                    # We check for the start of another tag like 【...】 or [... ] or key words directly
                    # A robust way is to look for the next occurrence of any key pattern's start char if followed by key text
                    # Or simpler: Split by '【' or '[' if valid keys follow, but simple split by '【' might be safer for this dataset
                    
                    # Check for subsequent keywords
                    for check_key in patterns.keys():
                        # We don't check the current key itself unless repeated? No, usually distinct.
                        if check_key == key: continue
                        for check_pattern in patterns[check_key]:
                            # Only need to match the start of the pattern roughly or the specific bracket
                            # Let's clean by finding the index of '【' or next key
                            # If we see '【' it is likely a new key start
                            if '【' in val:
                                val = val.split('【')[0].strip()
                            # Also check for specific pattern match in val just in case format is loose
                            p_match = re.search(check_pattern, val)
                            if p_match:
                                val = val[:p_match.start()].strip()

                    # If value is empty, it might be on the next line
                    if not val and i + 1 < len(lines):
                        val = lines[i+1].strip()
                    
                    # Clean punctuation from value start
                    val = re.sub(r'^[:：]', '', val).strip()
                    info[key] = val
                    break
                    
    return info
