from data_processor import (
    load_data, 
    process_task_1_1, 
    process_task_1_2, 
    process_task_1_3, 
    process_task_1_4,
    save_result2
)
import os
import argparse
from config import RESULT2_FILE

def main():
    parser = argparse.ArgumentParser(description="Process special medical food data.")
    parser.add_argument('--task', type=str, default='all', choices=['1.1', '1.2', '1.3', '1.4', 'all'], help='Specific task to run (default: all)')
    args = parser.parse_args()

    print(f"Starting processing with task: {args.task}...")
    
    # Load initial data
    try:
        df = load_data()
        print(f"Loaded {len(df)} records from data.xlsx")
    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # Task 1.1 Logic
    if args.task == '1.1' or args.task == 'all':
        print("\n--- Task 1.1: Nutrition Data Extraction ---")
        output_df_1_1 = process_task_1_1(df)
        
        # Display top 3 protein items for report
        print("\n[Report] Top 3 items by Protein (每100kJ):")
        if not output_df_1_1.empty:
            print(output_df_1_1[['注册证号', '蛋白质']].to_string(index=False))
        else:
            print("No data extracted.")

    # Task 1.2+ Logic pipeline
    run_1_2 = args.task in ['1.2', '1.3', '1.4', 'all']
    run_1_3 = args.task in ['1.3', '1.4', 'all']
    run_1_4 = args.task in ['1.4', 'all']
    
    # Execute Pipeline
    if run_1_2:
        print("\n--- Task 1.2: Basic Info Extraction ---")
        df = process_task_1_2(df)
        
        if run_1_3:
            print("\n--- Task 1.3: Classification ---")
            df = process_task_1_3(df)
            
            if run_1_4:
                print("\n--- Task 1.4: Registration Number Parsing ---")
                df = process_task_1_4(df)
        
        # Save Result 2 at the end of whatever processing happened
        save_result2(df)
    
    print("\nAll tasks completed successfully.")

if __name__ == "__main__":
    main()
