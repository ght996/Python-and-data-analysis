import os

# Base directory relative to this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

# Input paths
DATA_DIR = os.path.join(PROJECT_ROOT, '数据')
PDF_DIR = os.path.join(DATA_DIR, '特医食品说明书')
DATA_FILE = os.path.join(DATA_DIR, 'data.xlsx')

# Output paths
RESULT_DIR = os.path.join(PROJECT_ROOT, 'result')
RESULT1_FILE = os.path.join(RESULT_DIR, 'result1.xlsx')
RESULT2_FILE = os.path.join(RESULT_DIR, 'result2.xlsx')

# Ensure result directory exists
os.makedirs(RESULT_DIR, exist_ok=True)
