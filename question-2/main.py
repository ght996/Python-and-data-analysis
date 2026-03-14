import argparse
import os
import sys

# Ensure current directory is in path to import modules if running from root
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoader
from visualizer import Visualizer

def main():
    parser = argparse.ArgumentParser(description="Special Medical Food Data Analysis & Visualization (Task 2)")
    parser.add_argument('--task', type=str, choices=['2.1', '2.2', '2.3', '2.4', '2.5', 'all'],
                        default='all', help='Specify the sub-task to run')
    args = parser.parse_args()

    # Paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(base_dir) # ../
    result_dir = os.path.join(project_root, 'result')
    
    # Initialize
    print(f"Initializing DataLoader with result directory: {result_dir}")
    loader = DataLoader(result_dir)
    
    # Check if result files exist
    if not os.path.exists(loader.result1_path) or not os.path.exists(loader.result2_path):
        print("Error: Result files from Task 1 not found. Please run Task 1 first.")
        return

    # Load Data
    try:
        merged_df, df1, df2 = loader.load_data()
    except Exception as e:
        print(f"Failed to load data: {e}")
        return

    # Initialize Visualizer
    output_dir = os.path.join(result_dir, 'figures')
    viz = Visualizer(output_dir)
    print(f"Figures will be saved to: {output_dir}")

    # Task Execution
    if args.task == '2.1' or args.task == 'all':
        viz.plot_task_2_1(merged_df) # Needs '登记年份', '产品来源' (from result2)
        
    if args.task == '2.2' or args.task == 'all':
        viz.plot_task_2_2(merged_df) # Needs '适用人群类别', '产品来源' (from result2)
        
    if args.task == '2.3' or args.task == 'all':
        viz.plot_task_2_3(merged_df) # Needs '产品类别' (from result2)
        
    if args.task == '2.4' or args.task == 'all':
        viz.plot_task_2_4(merged_df) # Needs '脂肪', '蛋白质' (from result1)
        
    if args.task == '2.5' or args.task == 'all':
        viz.plot_task_2_5(merged_df) # Needs '适用人群' (from result2)

    print("Task 2 completed.")

if __name__ == "__main__":
    main()
