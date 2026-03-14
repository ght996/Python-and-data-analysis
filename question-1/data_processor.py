import pandas as pd
import os
import re
from config import DATA_FILE, PDF_DIR, RESULT1_FILE, RESULT2_FILE
from pdf_utils import extract_nutrition_from_pdf, extract_basic_info_from_pdf

def load_data():
    """Load the initial data file."""
    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(f"Data file not found at {DATA_FILE}")
    return pd.read_excel(DATA_FILE)

def process_task_1_1(df):
    """
    Task 1.1: Extract nutrition data for 182 items.
    Save to result1.xlsx.
    Return top 3 protein content items.
    """
    nutrition_columns = ['能量', '脂肪', '碳水化合物', '蛋白质', '钠', '氯', '钾', '磷']
    results = [] # List of dicts
    
    # Iterate through DataFrame
    for index, row in df.iterrows():
        reg_id = row['注册证号']
        pdf_path = os.path.join(PDF_DIR, f"{reg_id}.pdf")
        
        row_data = {'注册证号': reg_id}
        
        if os.path.exists(pdf_path):
            extracted_data = extract_nutrition_from_pdf(pdf_path)
            # Merge extracted data (keys match nutrition_columns)
            row_data.update(extracted_data)
        else:
            print(f"Warning: PDF not found for {reg_id}")
            # Fill with 0 as per requirements if file missing (or just keep 0 from init)
            for col in nutrition_columns:
                row_data[col] = 0
                
        results.append(row_data)

    result_df = pd.DataFrame(results)
    
    # Ensure columns order
    cols_order = ['注册证号'] + nutrition_columns
    result_df = result_df[cols_order]
    
    # Fill NaN with 0 (just incase)
    result_df.fillna(0, inplace=True)

    # Save to Excel
    result_df.to_excel(RESULT1_FILE, index=False)
    print(f"Task 1.1: Saved to {RESULT1_FILE}")
    
    # Find top 3 protein (蛋白质)
    # Ensure numeric
    result_df['蛋白质'] = pd.to_numeric(result_df['蛋白质'], errors='coerce').fillna(0)
    top3_protein = result_df.nlargest(3, '蛋白质')
    
    return top3_protein

def process_task_1_2(df):
    """
    Task 1.2: Extract Product Category, Tissue State, Target Population.
    Add columns to df.
    """
    new_columns = ['产品类别', '组织状态', '适用人群']
    
    # Check if columns exist, if not create
    for col in new_columns:
        if col not in df.columns:
            df[col] = "" # Initialize
            
    for index, row in df.iterrows():
        reg_id = row['注册证号']
        pdf_path = os.path.join(PDF_DIR, f"{reg_id}.pdf")
        
        if os.path.exists(pdf_path):
            info = extract_basic_info_from_pdf(pdf_path)
            # Update DataFrame
            for col in new_columns:
                df.at[index, col] = info.get(col, "")
        else:
             print(f"Warning: PDF not found for {reg_id}")

    return df # Modified dataframe

def process_task_1_3(df):
    """
    Task 1.3: Classify Target Population.
    Add '适用人群类别'.
    Logic: if contains '0-12月龄' or '婴儿' -> '特医婴配食品', else '1岁以上特医食品'.
    """
    def classify(text):
        if not isinstance(text, str):
            return '1岁以上特医食品' # Default if missing
        if '0-12月龄' in text or '婴儿' in text:
            return '特医婴配食品'
        return '1岁以上特医食品'
    
    df['适用人群类别'] = df['适用人群'].apply(classify)
    return df

def process_task_1_4(df):
    """
    Task 1.4: Parse Registration Number.
    Add '产品来源' and '登记年份'.
    Format: 国食注字 TY + 4位年份 + 4位顺序号
    顺序号第1位: 5 -> 进口, 0 -> 国产
    """
    def get_origin(reg_id):
        # Extract last 4 digits (sequence number)
        # Regex to find the pattern
        match = re.search(r'TY(\d{4})(\d{4})$', reg_id)
        if match:
            year = match.group(1)
            seq = match.group(2)
            first_digit = seq[0]
            
            origin = '进口产品' if first_digit == '5' else '国产产品'
            return origin, year
        return '未知', '未知'

    # Apply function
    # Use zip to apply to multiple columns
    df[['产品来源', '登记年份']] = df['注册证号'].apply(
        lambda x: pd.Series(get_origin(x))
    )
    
    return df

def save_result2(df):
    """Save result2.xlsx with all new columns."""
    # Ensure column order matches Task 1.4 Table 3 requirements in implied order
    # The image shows: 序号, 企业名称, 产品名称, 注册证号, 有效期至, ..., 适用人群类别, 产品来源, 登记年份
    
    try:
        df.to_excel(RESULT2_FILE, index=False)
        print(f"Task 1.2-1.4: Saved to {RESULT2_FILE}")
    except PermissionError:
        print(f"Error: Could not save to {RESULT2_FILE}. Please close the file if it is open in Excel/WPS and try again.")
    except Exception as e:
        print(f"Error saving file: {e}")
