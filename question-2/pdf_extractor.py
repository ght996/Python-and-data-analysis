import pdfplumber
import os
import re
import pandas as pd

class PDFExtractor:
    def __init__(self, folder_path):
        self.folder_path = folder_path

    def extract_all(self, file_names):
        """遍历并提取所有文件的信息"""
        results = []
        for index, file_name in enumerate(file_names):
            if not file_name.endswith('.pdf'):
                file_name += '.pdf'
            
            full_path = os.path.join(self.folder_path, file_name)
            
            if not os.path.exists(full_path):
                print(f"Warning: File not found {file_name}")
                continue

            try:
                # 提取特定信息
                fat, protein, usage_text = self._parse_pdf(full_path)
                
                results.append({
                    '注册证号': file_name.replace('.pdf', ''),
                    '脂肪含量': fat,
                    '蛋白质含量': protein,
                    '适用人群文本': usage_text
                })
                print(f"Processed {index+1}/{len(file_names)}: {file_name}")

            except Exception as e:
                print(f"Error processing {file_name}: {e}")
        
        return pd.DataFrame(results)

    def _parse_pdf(self, file_path):
        """解析单个PDF文件"""
        fat = 0.0
        protein = 0.0
        # 默认值
        usage_text = ""
        
        with pdfplumber.open(file_path) as pdf:
            text_content = ""
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_content += text
                
                # 尝试提取表格中的营养成分 (简化逻辑)
                # 假设表格中有 '项目', '每100g' 或 '每100mL' 列
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        # 清洗行数据
                        clean_row = [str(cell).strip().replace('\n', '') if cell else '' for cell in row]
                        
                        # 查找蛋白质
                        if any('蛋白质' in cell for cell in clean_row):
                            # 尝试获取数值，通常在第二或第三列
                            protein = self._extract_number_from_row(clean_row)
                        
                        # 查找脂肪
                        if any('脂肪' in cell for cell in clean_row):
                            fat = self._extract_number_from_row(clean_row)
            
            # 提取适用人群文本 (基于关键词定位段落)
            # 寻找 '适用人群' 关键字之后的文本直到下一个标题或句号
            match = re.search(r'适用人群[：:](.*?)(?=\n|。)', text_content, re.DOTALL)
            if match:
                usage_text = match.group(1).strip()
            # 如果没找到冒号，尝试更宽泛的匹配
            else:
                match = re.search(r'适用人群(.*?)(?=\n|。)', text_content, re.DOTALL)
                if match:
                    usage_text = match.group(1).strip()

        return fat, protein, usage_text

    def _extract_number_from_row(self, row):
        """从表格行中提取数值"""
        # 寻找第一个看起来像数字的非空单元格 (跳过第一个单元格，通常是项目名)
        for cell in row[1:]:
            # 移除单位 g, mg, kj, kcal 等
            cleaned = re.sub(r'[a-zA-Z\u4e00-\u9fa5/]+', '', cell).strip()
            if cleaned:
                try:
                    return float(cleaned)
                except ValueError:
                    continue
        return 0.0
