import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import jieba

# Configure Matplotlib for Chinese support
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False  # Fix minus sign display

class Visualizer:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def plot_task_2_1(self, df):
        """
        Task 2.1: Double line chart for approved quantity by registration year and product source.
        Args: df (pd.DataFrame): Contains '登记年份', '产品来源'.
        """
        print("Rendering Task 2.1: Double Line Chart...")
        
        # Group by Year and Source
        grouped = df.groupby(['登记年份', '产品来源']).size().unstack(fill_value=0)
        
        # Ensure imports and domestic are columns even if missing
        for col in ['进口产品', '国产产品']:
            if col not in grouped.columns:
                grouped[col] = 0
                
        # Sort index (Year)
        grouped.sort_index(inplace=True)
        
        plt.figure(figsize=(10, 6))
        plt.plot(grouped.index, grouped['进口产品'], marker='o', label='进口产品')
        plt.plot(grouped.index, grouped['国产产品'], marker='s', label='国产产品')
        
        plt.title('不同年份不同来源特医食品获批数量趋势', fontsize=14)
        plt.xlabel('年份', fontsize=12)
        plt.ylabel('获批数量', fontsize=12)
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.xticks(grouped.index) # Ensure years are integers
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'task_2_1.png'))
        plt.close()

    def plot_task_2_2(self, df):
        """
        Task 2.2: Sunburst Chart.
        Inner: User Population Category ('适用人群类别').
        Outer: Product Source ('产品来源').
        """
        print("Rendering Task 2.2: Sunburst Chart...")
        
        # Static Matplotlib Approximation (Nested Pie) because report might need static image
        # Outer ring: Source distribution within Category
        # Inner ring: Category Distribution
        
        # Group by Category (Inner)
        inner_counts = df['适用人群类别'].value_counts()
        
        # Group by both (Outer) - Order must align with inner wedges
        # We need to construct list of sizes and colors carefully        
        
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # Inner Pie
        wedges_inner, texts_inner = ax.pie(
            inner_counts, 
            radius=0.7,
            labels=inner_counts.index, 
            labeldistance=0.6,
            wedgeprops=dict(width=0.3, edgecolor='w')
        )
        
        # Outer Pie
        # Re-sort full list by categories to align with inner wedges
        outer_labels = []
        outer_sizes = []
        outer_colors = []
        
        # Color map for consistency
        cmap = plt.get_cmap("tab20c")
        
        # Iterate Categories in same order as inner pie
        for i, category in enumerate(inner_counts.index):
            subset = df[df['适用人群类别'] == category]
            source_counts = subset['产品来源'].value_counts()
            
            for source, count in source_counts.items():
                outer_labels.append(f"{source}\n({count})")
                outer_sizes.append(count)
                # Assign color based on category color but lighter/darker
                outer_colors.append(cmap(i * 4 + (0 if source=='国产产品' else 1)))
                
        wedges_outer, texts_outer = ax.pie(
            outer_sizes, 
            radius=1.0,
            labels=outer_labels,
            labeldistance=0.85,
            wedgeprops=dict(width=0.3, edgecolor='w'),
            colors=outer_colors
        )
        
        plt.title('特医食品适用人群类别与产品来源分布', fontsize=14)
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'task_2_2_static.png'))
        plt.close()

    def plot_task_2_3(self, df):
        """
        Task 2.3: Bar chart for approved quantity by Product Category (descending order).
        Args: df (pd.DataFrame): Contains '产品类别'.
        """
        print("Rendering Task 2.3: Bar Chart...")
        
        counts = df['产品类别'].value_counts().sort_values(ascending=False)
        
        plt.figure(figsize=(12, 6))
        bars = plt.bar(counts.index, counts.values, color='skyblue')
        
        plt.title('不同产品类别特医食品获批数量排名', fontsize=14)
        plt.xlabel('产品类别', fontsize=12)
        plt.ylabel('获批数量', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                     f'{int(height)}',
                     ha='center', va='bottom')
            
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'task_2_3.png'))
        plt.close()

    def plot_task_2_4(self, df):
        """
        Task 2.4: Histogram for Fat and Protein content distribution.
        Args: df (pd.DataFrame): Contains '脂肪', '蛋白质'.
        """
        print("Rendering Task 2.4: Histogram...")
        
        # Clean data: convert to numeric, drop NaNs
        fat = pd.to_numeric(df['脂肪'], errors='coerce').fillna(0)
        protein = pd.to_numeric(df['蛋白质'], errors='coerce').fillna(0)
        
        # Filter logic: Keep realistic values (0 < x < 50)
        fat = fat[(fat > 0) & (fat < 50)] 
        protein = protein[(protein > 0) & (protein < 50)]

        plt.figure(figsize=(12, 7))
        
        # Calculate common bins for alignment
        min_val = min(fat.min(), protein.min())
        max_val = max(fat.max(), protein.max())
        bins = np.linspace(min_val, max_val, 30) # Slightly fewer bins for side-by-side clarity

        # Plot Side-by-Side Histogram (Dodged)
        # Passing a list of datasets [fat, protein] makes matplotlib plot them side-by-side
        # This avoids overlap issues completely
        plt.hist([fat, protein], bins=bins, label=['脂肪含量', '蛋白质含量'], 
                 color=['#FFB347', '#87CEEB'], edgecolor='black', alpha=0.8)
        
        plt.title('特医食品脂肪与蛋白质含量频数分布直方图', fontsize=16)
        plt.xlabel('含量 (g/100kJ)', fontsize=14)
        plt.ylabel('频数', fontsize=14)
        plt.legend(fontsize=12)
        plt.grid(axis='y', linestyle='--', alpha=0.5)
        
        # Add a text box with statistics
        stats_text = (
            f"脂肪 (n={len(fat)}):\n  Mean: {fat.mean():.2f}\n  Max: {fat.max():.2f}\n\n"
            f"蛋白质 (n={len(protein)}):\n  Mean: {protein.mean():.2f}\n  Max: {protein.max():.2f}"
        )
        plt.text(0.95, 0.95, stats_text, transform=plt.gca().transAxes, 
                 fontsize=10, verticalalignment='top', horizontalalignment='right',
                 bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'task_2_4.png'), dpi=300)
        plt.close()

    def plot_task_2_5(self, df):
        """
        Task 2.5: Word Cloud for Target Population.
        Args: df (pd.DataFrame): Contains '适用人群'.
        """
        print("Rendering Task 2.5: Word Cloud...")
        
        text = " ".join(df['适用人群'].dropna().astype(str).tolist())
        
        # Define stop words manually
        stop_words = set([
            "的", "了", "和", "是", "就", "都", "而", "及", "与", "或", "或者", "等",
            "在", "对", "为", "之", "以", "于", "中", "下", "上", "后", "前",
            "岁", "需要", "人群", "适用", "配方", "食品", "特殊", "医学", "用途",
            "使用", "辅助", "补充", "情况", "状况", "状态", "导致", "引起", "造成",
            "具有", "存在", "进行", "建议", "医生", "指导", "食用", "营养", "管理",
            "以上", "以下", "阶段", "时期", "月龄", "出生", "体重", "早产", "不足",
            "不能", "受限", "障碍", "紊乱", "不耐受", "难治性", "患者", "对于", "供给",
            # Basic non-medical connectives
            "一种", "由于", "因为", "所以", "如果", "但是", "以及", "根据", "目的"
        ])
        
        # Perform segmentation
        seg_list = jieba.cut(text)
        
        # Filter words
        filtered_words = []
        for word in seg_list:
            word = word.strip()
            if len(word) > 1 and word not in stop_words:
                 filtered_words.append(word)
                 
        cleaned_text = " ".join(filtered_words)
        
        # Generate Word Cloud
        font_path = "C:/Windows/Fonts/msyh.ttc"
        if not os.path.exists(font_path):
             font_path = "C:/Windows/Fonts/simhei.ttf"
             
        wc = WordCloud(
            font_path=font_path,
            width=1000,
            height=800,
            background_color='white',
            collocations=False, # Avoid repeating words
            prefer_horizontal=1.0, # Force horizontal text for readability
            random_state=42 # Consistent results
        ).generate(cleaned_text)
        
        plt.figure(figsize=(10, 8))
        plt.imshow(wc, interpolation='bilinear')
        plt.axis('off')
        plt.title('特医食品适用人群特征词云图', fontsize=16)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'task_2_5.png'), dpi=300)
        plt.close()
