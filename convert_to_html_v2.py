import json
import os
import re
from datetime import datetime

def escape_html(text):
    """转义HTML特殊字符"""
    text = text.replace('&', '&amp;')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    text = text.replace('"', '&quot;')
    text = text.replace("'", '&#39;')
    return text

def parse_chapters(txt_content):
    """解析output.txt中的章节结构"""
    chapters = []
    
    # 匹配章节标题: 一、xxx 或 二：xxx (每行一个)
    chapter_pattern = r'^([一二三四五六七八九十]+)[、:：]\s*(.+)$'
    matches = list(re.finditer(chapter_pattern, txt_content, re.MULTILINE))
    
    for i, match in enumerate(matches):
        start_pos = match.start()
        end_pos = matches[i+1].start() if i+1 < len(matches) else len(txt_content)
        
        chapter_num = match.group(1)
        chapter_title = match.group(2).strip()
        chapter_content = txt_content[start_pos:end_pos]
        
        chapters.append({
            'num': chapter_num,
            'title': chapter_title,
            'content': chapter_content
        })
    
    return chapters

def generate_html(chapters, thematic_data):
    """生成带有目录和内容的HTML"""
    
    # 构建目录
    sidebar_items = ''
    for chapter in chapters:
        chapter_id = f"chapter-{chapter['num']}"
        sidebar_items += f'''
        <a href="#{chapter_id}" class="nav-item">{escape_html(chapter['num'])}、{escape_html(chapter['title'])}</a>'''
    
    # 生成各章节内容
    chapters_html = ''
    for chapter in chapters:
        chapter_id = f"chapter-{chapter['num']}"
        # 简单地将文本转换为HTML段落
        content_lines = chapter['content'].split('\n')
        paragraphs = ''
        for line in content_lines:
            if line.strip():
                paragraphs += f'<p>{escape_html(line)}</p>\n'
        
        chapters_html += f'''
        <div id="{chapter_id}" class="chapter">
            <h2>{escape_html(chapter['num'])}、{escape_html(chapter['title'])}</h2>
            {paragraphs}
        </div>'''
    
    # 完整的HTML文档
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>全球电信运营商AI IDC业务洞察报告</title>
    <style>
        body {{
            font-family: "Microsoft YaHei", Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
        }}
        .container {{
            display: flex;
            min-height: 100vh;
        }}
        .sidebar {{
            width: 250px;
            background-color: #2c3e50;
            color: white;
            position: fixed;
            height: 100vh;
            overflow-y: auto;
            transition: all 0.3s;
            z-index: 1000;
        }}
        .sidebar.collapsed {{
            transform: translateX(-250px);
        }}
        .sidebar-header {{
            padding: 20px;
            background-color: #34495e;
            text-align: center;
        }}
        .sidebar-toggle {{
            position: fixed;
            top: 20px;
            left: 20px;
            z-index: 1001;
            background-color: #2c3e50;
            color: white;
            border: none;
            padding: 10px 15px;
            cursor: pointer;
            border-radius: 5px;
        }}
        .sidebar-toggle:hover {{
            background-color: #34495e;
        }}
        .content {{
            margin-left: 250px;
            padding: 20px;
            background-color: white;
            flex: 1;
            transition: all 0.3s;
        }}
        .content.expanded {{
            margin-left: 0;
        }}
        .chapter {{
            margin-bottom: 40px;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 5px;
        }}
        .chapter h2 {{
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }}
        .chapter p {{
            text-indent: 2em;
            margin: 10px 0;
        }}
        .nav-item {{
            display: block;
            padding: 10px 20px;
            color: white;
            text-decoration: none;
            border-bottom: 1px solid #34495e;
        }}
        .nav-item:hover {{
            background-color: #34495e;
        }}
        .data-source {{
            font-size: 0.9em;
            color: #7f8c8d;
            font-style: italic;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="sidebar" id="sidebar">
            <div class="sidebar-header">
                <h3>目录</h3>
            </div>
            {sidebar_items}
        </div>
        <button class="sidebar-toggle" id="toggleBtn" onclick="toggleSidebar()">☰</button>
        <div class="content" id="content">
            <h1>全球电信运营商AI IDC业务洞察报告</h1>
            <p class="data-source">生成日期: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p class="data-source">数据来源: AI IDC数据搜集与整合流水线</p>
            {chapters_html}
        </div>
    </div>
    <script>
        function toggleSidebar() {{
            const sidebar = document.getElementById('sidebar');
            const content = document.getElementById('content');
            const btn = document.getElementById('toggleBtn');
            
            sidebar.classList.toggle('collapsed');
            content.classList.toggle('expanded');
            
            if (sidebar.classList.contains('collapsed')) {{
                btn.style.left = '20px';
            }} else {{
                btn.style.left = '270px';
            }}
        }}
    </script>
</body>
</html>'''
    
    return html

def main():
    # 数据源路径
    datasource_dir = r"E:\docs\IDC\2026 Strategy Insight\datasource"
    output_txt_path = os.path.join(datasource_dir, "output.txt")
    thematic_json_path = os.path.join(datasource_dir, "thematic_data.json")
    html_output_path = os.path.join(datasource_dir, "ai-idc-global-market-insight-2026.html")
    
    # 读取TXT内容
    with open(output_txt_path, 'r', encoding='utf-8') as f:
        txt_content = f.read()
    
    # 读取JSON数据
    thematic_data = {}
    if os.path.exists(thematic_json_path):
        with open(thematic_json_path, 'r', encoding='utf-8') as f:
            thematic_data = json.load(f)
    
    # 解析章节结构
    chapters = parse_chapters(txt_content)
    print(f"解析到 {len(chapters)} 个章节")
    
    # 生成HTML
    html_content = generate_html(chapters, thematic_data)
    
    # 写入HTML文件
    with open(html_output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # 验证结果
    file_size = os.path.getsize(html_output_path)
    print(f"HTML报告生成成功: {html_output_path}")
    print(f"文件大小: {file_size:,} 字节")
    
    # 统计章节数量
    with open(html_output_path, 'r', encoding='utf-8') as f:
        content = f.read()
        chapters_count = content.count('class="chapter"')
        print(f"章节数量: {chapters_count}")

if __name__ == "__main__":
    main()