import json
import os
import re
from datetime import datetime

def convert_txt_to_html(txt_path, json_path, output_path):
    """将output.txt转换为带目录的HTML报告"""
    
    # 读取TXT内容
    with open(txt_path, 'r', encoding='utf-8') as f:
        txt_content = f.read()
    
    # 读取JSON数据
    thematic_data = {}
    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            thematic_data = json.load(f)
    
    # 解析章节结构
    chapters = []
    current_chapter = None
    current_content = []
    
    # 匹配章节标题
    chapter_pattern = r'={3,}\s*([一二三四五六七八九十]+)\s*[:：]\s*([^=]+)'
    chapter_matches = list(re.finditer(chapter_pattern, txt_content))
    
    for i, match in enumerate(chapter_matches):
        start_pos = match.start()
        end_pos = chapter_matches[i+1].start() if i+1 < len(chapter_matches) else len(txt_content)
        
        chapter_num = match.group(1)
        chapter_title = match.group(2).strip()
        chapter_content = txt_content[start_pos:end_pos]
        
        chapters.append({
            'num': chapter_num,
            'title': chapter_title,
            'content': chapter_content
        })
    
    # 生成HTML
    html_content = generate_html(chapters, thematic_data)
    
    # 写入HTML文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return output_path

def generate_html(chapters, thematic_data):
    """生成带有目录和内容的HTML"""
    
    # HTML头部
    html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>全球电信运营商AI IDC业务洞察报告</title>
    <style>
        body {
            font-family: "Microsoft YaHei", Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
        }
        .container {
            display: flex;
            min-height: 100vh;
        }
        .sidebar {
            width: 250px;
            background-color: #2c3e50;
            color: white;
            position: fixed;
            height: 100vh;
            overflow-y: auto;
            transition: all 0.3s;
            z-index: 1000;
        }
        .sidebar.collapsed {
            transform: translateX(-250px);
        }
        .sidebar-header {
            padding: 20px;
            background-color: #34495e;
            text-align: center;
        }
        .sidebar-toggle {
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
        }
        .sidebar-toggle:hover {
            background-color: #34495e;
        }
        .nav-menu {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        .nav-item {
            padding: 10px 20px;
            border-bottom: 1px solid #34495e;
        }
        .nav-item:hover {
            background-color: #34495e;
        }
        .nav-link {
            color: white;
            text-decoration: none;
            display: block;
        }
        .main-content {
            flex: 1;
            margin-left: 250px;
            padding: 20px;
            transition: all 0.3s;
        }
        .main-content.expanded {
            margin-left: 0;
        }
        .chapter {
            background-color: white;
            margin-bottom: 20px;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .chapter-title {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        .chapter-content {
            white-space: pre-wrap;
            font-family: "Consolas", monospace;
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #3498db;
        }
        .data-source {
            font-size: 0.8em;
            color: #7f8c8d;
            font-style: italic;
        }
        .icon {
            margin-right: 5px;
        }
    </style>
</head>
<body>
    <button class="sidebar-toggle" onclick="toggleSidebar()">☰ 目录</button>
    
    <div class="container">
        <div class="sidebar" id="sidebar">
            <div class="sidebar-header">
                <h2>报告目录</h2>
            </div>
            <ul class="nav-menu">
'''
    
    # 添加目录项
    for chapter in chapters:
        html += f'''                <li class="nav-item">
                    <a href="#chapter-{chapter['num']}" class="nav-link">
                        <span class="icon">📊</span>{chapter['num']}、{chapter['title']}
                    </a>
                </li>
'''
    
    html += '''            </ul>
        </div>
        
        <div class="main-content" id="mainContent">
            <div class="chapter" id="chapter-header">
                <h1 class="chapter-title">全球电信运营商AI IDC业务洞察报告</h1>
                <p><strong>生成日期:</strong> ''' + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + '''</p>
                <p><strong>方法论:</strong> BLM业务领先模型</p>
                <p><strong>数据范围:</strong> 全球</p>
                <p><strong>数据来源:</strong> 各章节标注的具体来源</p>
            </div>
'''
    
    # 添加章节内容
    for chapter in chapters:
        html += f'''            <div class="chapter" id="chapter-{chapter['num']}">
                <h2 class="chapter-title">{chapter['num']}、{chapter['title']}</h2>
                <div class="chapter-content">
'''
        
        # 处理章节内容，添加数据源标注
        content_lines = chapter['content'].split('\n')
        for line in content_lines:
            if line.strip():
                # 检测是否包含数据源信息
                if 'source' in line.lower() or '数据来源' in line:
                    html += f'<p class="data-source">{line}</p>\n'
                else:
                    html += f'<p>{line}</p>\n'
        
        html += '''                </div>
            </div>
'''
    
    # HTML尾部
    html += '''        </div>
    </div>
    
    <script>
        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            const mainContent = document.getElementById('mainContent');
            
            sidebar.classList.toggle('collapsed');
            mainContent.classList.toggle('expanded');
        }
        
        // 平滑滚动
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', function(e) {
                e.preventDefault();
                const targetId = this.getAttribute('href').substring(1);
                const targetElement = document.getElementById(targetId);
                
                if (targetElement) {
                    targetElement.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    </script>
</body>
</html>'''
    
    return html

# 主程序
if __name__ == "__main__":
    datasource_dir = r"E:\docs\IDC\2026 Strategy Insight\datasource"
    output_txt_path = os.path.join(datasource_dir, "output.txt")
    thematic_json_path = os.path.join(datasource_dir, "thematic_data.json")
    html_output_path = os.path.join(datasource_dir, "ai-idc-global-market-insight-2026.html")
    
    try:
        result_path = convert_txt_to_html(output_txt_path, thematic_json_path, html_output_path)
        print(f"[SUCCESS] HTML报告生成成功: {result_path}")
        
        # 验证文件大小
        file_size = os.path.getsize(result_path)
        print(f"[SIZE] 文件大小: {file_size:,} 字节")
        
        # 统计章节数量
        with open(result_path, 'r', encoding='utf-8') as f:
            content = f.read()
            chapters = re.findall(r'id="chapter-(.)"', content)
            print(f"[CHAPTERS] 章节数量: {len(chapters)}")
            
    except Exception as e:
        print(f"[ERROR] 生成失败: {e}")
