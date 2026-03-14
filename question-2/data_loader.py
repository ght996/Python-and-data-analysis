import pandas as pd
import os

class DataLoader:
    def __init__(self, result_dir):
        """
        Initialize DataLoader with path to result directory.
        Expects 'result1.xlsx' and 'result2.xlsx'.
        """
        self.result_dir = result_dir
        self.result1_path = os.path.join(result_dir, 'result1.xlsx')
        self.result2_path = os.path.join(result_dir, 'result2.xlsx')

    def load_data(self):
        """
        Load result1 and result2 dataframes.
        Returns:
            merged_df (pd.DataFrame): Merged DataFrame on '注册证号'.
            df1 (pd.DataFrame): result1.xlsx data.
            df2 (pd.DataFrame): result2.xlsx data.
        """
        if not os.path.exists(self.result1_path):
            raise FileNotFoundError(f"Result file not found: {self.result1_path}")
        if not os.path.exists(self.result2_path):
            raise FileNotFoundError(f"Result file not found: {self.result2_path}")
        
        # Load DataFrames
        df1 = pd.read_excel(self.result1_path)
        df2 = pd.read_excel(self.result2_path)
        
        # Strip potential spaces in registration numbers for clean merging
        df1['注册证号'] = df1['注册证号'].astype(str).str.strip()
        df2['注册证号'] = df2['注册证号'].astype(str).str.strip()
        
        # Merge - Inner merge ensures we only keep records present in both (should be 1:1)
        merged_df = pd.merge(df2, df1, on='注册证号', how='inner', suffixes=('_meta', '_nutri'))
        
        # Ensure '登记年份' is numeric for plotting
        if '登记年份' in merged_df.columns:
            merged_df['登记年份'] = pd.to_numeric(merged_df['登记年份'], errors='coerce')
            
        print(f"Merged Data: {len(merged_df)} rows.")
        return merged_df, df1, df2
