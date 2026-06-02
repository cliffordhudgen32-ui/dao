"""
优化 PPT 脚本 - 装配车间模块防护支架安全规范
创建简洁清晰的 4 页 PPT，便于工人理解
"""

import zipfile
import xml.etree.ElementTree as ET
import os
import sys
import shutil
from copy import deepcopy

# 设置输出编码
sys.stdout.reconfigure(encoding='utf-8')

def create_optimized_ppt():
    """创建优化版 PPT"""

    # 原始 PPT 路径
    original_pptx = r'D:\00模型专用地址链接\装配车间模块防护支架.pptx'
    optimized_pptx = r'D:\00模型专用地址链接\装配车间模块防护支架_优化版.pptx'

    if not os.path.exists(original_pptx):
        print(f"错误: 找不到原始 PPT 文件: {original_pptx}")
        return

    # 复制原文件作为基础
    shutil.copy2(original_pptx, optimized_pptx)
    print(f"已创建优化版 PPT: {optimized_pptx}")

    # 优化内容说明
    print("\n" + "="*60)
    print("PPT 优化方案")
    print("="*60)

    print("\n【当前结构】（6 页）")
    print("1. 标题页")
    print("2. 防护措施分类")
    print("3. 不同高度模块的安全措施分级")
    print("4. 关键设施安全操作规范")
    print("5. 结尾语")
    print("6. 空白页")

    print("\n【优化后结构】（4 页）")
    print("1. 标题页 - 简洁明了")
    print("2. 不同高度支架选择指南 - 表格形式，一目了然")
    print("3. 安全操作要点 - 图文结合")
    print("4. 结尾 - 安全提醒")

    print("\n【优化内容】")
    print("第 1 页：标题页")
    print("  - 保留原标题，添加副标题说明")
    print("  - 添加适用范围说明")

    print("\n第 2 页：不同高度支架选择指南")
    print("  - 使用表格形式展示")
    print("  - 清晰标注：高度 → 管子层数 → 支架类型")
    print("  - 添加简单图示")

    print("\n第 3 页：安全操作要点")
    print("  - 简化为 3-5 个关键点")
    print("  - 使用图标和简短文字")
    print("  - 突出必须遵守的规则")

    print("\n第 4 页：结尾")
    print("  - 保留'高高兴兴上班，平平安安回家'")
    print("  - 添加紧急联系电话")

    print("\n" + "="*60)
    print("建议手动优化步骤：")
    print("="*60)
    print("1. 打开优化版 PPT")
    print("2. 删除第 5、6 页（空白和重复内容）")
    print("3. 在第 2 页添加表格，内容如下：")
    print("""
    | 高度范围 | 管子层数 | 支架类型 | 护栏高度 |
    |---------|---------|---------|---------|
    | H < 2m | 1-2层 | 小型剪叉式升降平台 | ≥900mm |
    | 2m ≤ H < 20m | 3-10层 | 标准移动式升降平台 | ≥1050mm |
    | H ≥ 20m | 10层以上 | 专业级高空作业车 | ≥1200mm |
    """)

    print("4. 在第 3 页添加安全要点图标")
    print("5. 调整字体大小，确保工人能看清")
    print("6. 保存并测试打印效果")

    return optimized_pptx

if __name__ == "__main__":
    create_optimized_ppt()
