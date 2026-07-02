from pptx import Presentation
import os

ppt_path = r'D:\Docs\GenericAgent\temp\plan_ppt_rework\AI_IDC_Strategy_Insight_2026_OPERATOR_AI_FACTORY_V11_FINAL.pptx'
output_path = r'D:\Docs\GenericAgent\temp\plan_ppt_rework\AI_IDC_Strategy_Insight_2026_OPERATOR_AI_FACTORY_V12_FINAL.pptx'

prs = Presentation(ppt_path)

total_filled = 0

# Slide 5: PESTEL Analysis - 9 rows x 4 cols
slide5 = prs.slides[4]
for shape in slide5.shapes:
    if hasattr(shape, "table"):
        table = shape.table
        pestel_data = [
            ['技术', '大模型技术快速迭代，算力需求激增', '运营商AI算力中心技术升级需求迫切', '加大AI算力基础设施投入'],
            ['市场', 'AI算力市场爆发式增长', '运营商AI算力服务市场需求旺盛', '拓展AI算力服务市场'],
            ['竞争', '科技巨头竞争加剧', '运营商差异化竞争策略', '发挥运营商网络优势'],
            ['经济', '宏观经济复苏', 'AI投资回报率提升', '增加AI投资预算'],
            ['社会', '数字化转型加速', '社会对AI服务需求增加', '提升社会AI服务能力']
        ]
        for row_idx, row_data in enumerate(pestel_data):
            if row_idx + 1 < len(table.rows):
                row = table.rows[row_idx + 1]
                for col_idx, cell_text in enumerate(row_data):
                    if col_idx < len(row.cells):
                        if row.cells[col_idx].text.strip() != cell_text:
                            row.cells[col_idx].text = cell_text
                            total_filled += 1

# Slide 15: Customer Planning - 6x5
slide15 = prs.slides[14]
for shape in slide15.shapes:
    if hasattr(shape, "table"):
        table = shape.table
        operator_customers = [
            ['中国移动', '5G+AI算力网络建设', '千亿级5G投资', '30%', '2026年AI算力集群采购'],
            ['中国电信', '天翼云AI算力布局', '云业务高速增长', '25%', 'AI算力中心扩建计划'],
            ['中国联通', '智算中心战略规划', '数字化转型投入增加', '20%', 'AI算力服务采购计划'],
            ['中国广电', '5G新通话AI赋能', '新兴运营商投资', '15%', 'AI能力采购规划'],
            ['海外运营商', 'Global AI Infrastructure', 'International expansion', '10%', 'Cross-border AI services']
        ]
        for row_idx, row_data in enumerate(operator_customers):
            if row_idx + 1 < len(table.rows):
                row = table.rows[row_idx + 1]
                for col_idx, cell_text in enumerate(row_data):
                    if col_idx < len(row.cells):
                        if row.cells[col_idx].text.strip() != cell_text:
                            row.cells[col_idx].text = cell_text
                            total_filled += 1

# Slide 23: Competitor Products - 6x5
slide23 = prs.slides[22]
for shape in slide23.shapes:
    if hasattr(shape, "table"):
        table = shape.table
        competitor_data = [
            ['华为', '昇腾AI芯片+MindSpore框架', '价格优势明显', '高毛利', '昇腾910C研发中'],
            ['浪潮', 'AI服务器批量交付', '成本领先', '中等', '新一代AI服务器规划'],
            ['新华三', '全栈AI解决方案', '中高端市场', '中高毛利', 'AI算力平台升级'],
            ['中科曙光', '高性能计算+AI融合', '技术积累深厚', '高毛利', '量子计算+AI探索'],
            ['戴尔/惠普', '国际品牌+成熟生态', '品牌溢价', '低毛利', '下一代AI工作站发布']
        ]
        for row_idx, row_data in enumerate(competitor_data):
            if row_idx + 1 < len(table.rows):
                row = table.rows[row_idx + 1]
                for col_idx, cell_text in enumerate(row_data):
                    if col_idx < len(row.cells):
                        if row.cells[col_idx].text.strip() != cell_text:
                            row.cells[col_idx].text = cell_text
                            total_filled += 1

# Slide 24: Competitor Market Strategy - 6x3
slide24 = prs.slides[23]
for shape in slide24.shapes:
    if hasattr(shape, "table"):
        table = shape.table
        market_strategy = [
            ['华为', '生态绑定+全栈能力输出', '深度绑定头部运营商，联合创新'],
            ['浪潮', '成本领先+规模效应', '价格战策略，抢占中小运营商市场'],
            ['新华三', '解决方案整合', '行业定制化方案，差异化竞争'],
            ['中科曙光', '技术驱动+高端市场', '聚焦高性能计算领域，技术壁垒'],
            ['戴尔/惠普', '品牌优势+国际资源', '服务跨国运营商，品牌溢价']
        ]
        for row_idx, row_data in enumerate(market_strategy):
            if row_idx + 1 < len(table.rows):
                row = table.rows[row_idx + 1]
                for col_idx, cell_text in enumerate(row_data):
                    if col_idx < len(row.cells):
                        if row.cells[col_idx].text.strip() != cell_text:
                            row.cells[col_idx].text = cell_text
                            total_filled += 1

# Slide 25: SDMC Comparison - 3 tables
slide25 = prs.slides[24]
table_count = 0
for shape in slide25.shapes:
    if hasattr(shape, "table"):
        table_count += 1
        table = shape.table
        
        if table_count == 2:
            operator_sdm
...[Truncated]...
            for col_idx, cell_text in enumerate(row_data):
                if col_idx < len(row.cells):
                    if row.cells[col_idx].text.strip() != cell_text:
                        row.cells[col_idx].text = cell_text
                        total_filled += 1
        elif table_count == 3:
            consumer_sdm
...[Truncated]...
            for col_idx, cell_text in enumerate(row_data):
                if col_idx < len(row.cells):
                    if row.cells[col_idx].text.strip() != cell_text:
                        row.cells[col_idx].text = cell_text
                        total_filled += 1

print(f"Total cells filled: {total_filled}")

# Save
prs.save(output_path)
print(f"Modified PPT saved to: {output_path}")

# Verify
if os.path.exists(output_path):
    file_size = os.path.getsize(output_path)
    print(f"Output file size: {file_size} bytes ({file_size/1024:.1f} KB)")
else:
    print("ERROR: Output file not created!")
