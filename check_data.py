import json
import os
import re
from datetime import datetime

# 数据源路径
datasource_dir = r"E:\docs\IDC\2026 Strategy Insight\datasource"
output_txt_path = os.path.join(datasource_dir, "output.txt")
thematic_json_path = os.path.join(datasource_dir, "thematic_data.json")
html_output_path = os.path.join(datasource_dir, "ai-idc-global-market-insight-2026.html")

# 读取output.txt
with open(output_txt_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 打印基本信息
print("=== output.txt 基本信息 ===")
print(f"字符数: {len(content)}")
print(f"行数: {len(content.splitlines())}")

# 检查章节结构
chapters = re.findall(r'={3,}\s*([一二三四五六七八九十]+)\s*[:：]\s*([^=]+)', content)
print(f"\n=== 章节结构 ===")
for chapter_num, chapter_title in chapters:
    print(f"{chapter_num}: {chapter_title.strip()}")

# 读取thematic_data.json
if os.path.exists(thematic_json_path):
    with open(thematic_json_path, 'r', encoding='utf-8') as f:
        thematic_data = json.load(f)
    
    print("\n=== thematic_data.json 基本信息 ===")
    print(f"主题数量: {len(thematic_data)}")
    for key, value in thematic_data.items():
        if isinstance(value, list):
            print(f"  {key}: {len(value)} items")
        else:
            print(f"  {key}: {type(value)}")

# 检查PDF文件大小
pdf_files = [f for f in os.listdir(datasource_dir) if f.endswith('.pdf')]
print(f"\n=== PDF文件 ===")
print(f"PDF数量: {len(pdf_files)}")
for pdf in pdf_files:
    pdf_path = os.path.join(datasource_dir, pdf)
    size = os.path.getsize(pdf_path)
    print(f"  {pdf}: {size} bytes")

# 检查HTML输出路径是否存在
if os.path.exists(html_output_path):
    html_size = os.path.getsize(html_output_path)
    print(f"\n=== 现有HTML文件 ===")
    print(f"文件名: {html_output_path}")
    print(f"大小: {html_size} bytes")
else:
    print(f"\n=== HTML文件不存在 ===")
    print(f"输出路径: {html_output_path}")
