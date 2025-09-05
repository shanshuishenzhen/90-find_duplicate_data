#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试题库查重功能 - 验证智能匹配算法
用于测试序号465和647这两道相似题目是否能被正确识别为重复
"""

import pandas as pd
import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from find_duplicate import DuplicateChecker

def create_test_data():
    """
    创建包含序号465和647题目的测试数据
    """
    test_data = {
        '序号': [465, 647],
        '认定点代码': ['B-C-E-004', 'A-B-D-001'],
        '题型代码': ['B（单选题）', 'B（单选题）'],
        '试题（题干）': [
            '霍兰德职业兴趣理论将职业环境分为（    ）。',
            '霍兰德职业兴趣理论将人格类型分为（    ）。'
        ],
        '试题（选项A）': ['3种基本类型', '3种基本类型'],
        '试题（选项B）': ['6种典型类型', '9种复合类型'],
        '试题（选项C）': ['9种复合类型', '6种典型类型'],
        '试题（选项D）': ['12种专业类型', '12种专业类型'],
        '试题（选项E）': ['', ''],
        '【图】及位置': ['', ''],
        '正确答案': ['B', 'C'],
        '难度代码': ['2（易）', '3（中）'],
        '一致性代码': ['5（好）', '5（好）'],
        '解析': ['', '']
    }
    
    return pd.DataFrame(test_data)

def test_similarity_calculation():
    """
    测试相似度计算功能
    """
    print("=" * 60)
    print("测试相似度计算功能")
    print("=" * 60)
    
    # 创建测试数据
    df = create_test_data()
    
    # 创建查重器实例
    finder = DuplicateChecker()
    
    # 获取两道题目的数据
    row1 = df.iloc[0]
    row2 = df.iloc[1]
    
    print(f"题目1 (序号{row1['序号']}): {row1['试题（题干）']}")
    print(f"题目2 (序号{row2['序号']}): {row2['试题（题干）']}")
    print()
    
    # 计算相似度
    stem_sim, options_sim = finder.calculate_similarity(row1, row2)
    print(f"题干相似度: {stem_sim:.1f}%")
    
    # 计算选项相似度
    options1 = [row1[f'试题（选项{opt}）'] for opt in ['A', 'B', 'C', 'D'] if row1[f'试题（选项{opt}）']]
    options2 = [row2[f'试题（选项{opt}）'] for opt in ['A', 'B', 'C', 'D'] if row2[f'试题（选项{opt}）']]
    
    print(f"题目1选项: {options1}")
    print(f"题目2选项: {options2}")
    print(f"选项相似度: {options_sim}")
    
    # 计算平均选项相似度
    valid_options_sim = [sim for sim in options_sim if sim > 0]
    if valid_options_sim:
        avg_options_sim = sum(valid_options_sim) / len(valid_options_sim)
        print(f"平均选项相似度: {avg_options_sim:.1f}%")
    else:
        avg_options_sim = 0.0
        print("无有效选项相似度")
    
    return stem_sim, avg_options_sim

def test_duplicate_detection():
    """
    测试重复检测功能
    """
    print("\n" + "=" * 60)
    print("测试重复检测功能")
    print("=" * 60)
    
    # 创建测试数据
    df = create_test_data()
    
    # 创建查重器实例
    finder = DuplicateChecker()
    
    # 测试不同模式和阈值
    test_configs = [
        {'mode': 'full', 'threshold': 70},
        {'mode': 'full', 'threshold': 80},
        {'mode': 'question_only', 'threshold': 70},
        {'mode': 'question_only', 'threshold': 80},
    ]
    
    # 如果存在smart_match模式，也测试它
    if hasattr(finder, 'is_duplicate'):
        test_configs.extend([
            {'mode': 'smart_match', 'threshold': 70},
            {'mode': 'smart_match', 'threshold': 80},
        ])
    
    for config in test_configs:
        print(f"\n测试配置: 模式={config['mode']}, 阈值={config['threshold']}%")
        
        # 设置配置
        finder.config['threshold'] = config['threshold']
        finder.config['mode'] = config['mode']
        
        # 获取两道题目的数据
        row1 = df.iloc[0]
        row2 = df.iloc[1]
        
        # 检测是否重复
        try:
            # 先计算相似度
            stem_sim, options_sim = finder.calculate_similarity(row1, row2)
            # 再判断是否重复
            is_dup = finder.is_duplicate(stem_sim, options_sim)
            print(f"结果: {'重复' if is_dup else '不重复'} (题干:{stem_sim:.1f}%, 选项:{[f'{s:.1f}' for s in options_sim]})")
        except Exception as e:
            print(f"错误: {e}")

def test_find_duplicates():
    """
    测试完整的查重流程
    """
    print("\n" + "=" * 60)
    print("测试完整查重流程")
    print("=" * 60)
    
    # 创建测试数据
    df = create_test_data()
    
    # 创建查重器实例
    finder = DuplicateChecker()
    
    # 设置配置
    finder.config['mode'] = 'smart_match'
    finder.config['threshold'] = 75
    
    print(f"使用配置: 模式=smart_match, 阈值=75%")
    
    try:
        # 设置数据
        finder.df = df
        
        # 执行查重
        success = finder.find_duplicates()
        
        if success:
            print(f"\n查重结果:")
            # 查找重复标记列
            duplicate_cols = [col for col in finder.df.columns if '重复标记' in col]
            detail_cols = [col for col in finder.df.columns if '相似度详情' in col]
            
            if duplicate_cols:
                result_cols = ['序号', '试题（题干）'] + duplicate_cols + detail_cols
                available_cols = [col for col in result_cols if col in finder.df.columns]
                print(finder.df[available_cols].to_string(index=False))
                
                # 检查是否找到重复项
                for dup_col in duplicate_cols:
                    duplicates = finder.df[finder.df[dup_col].notna() & (finder.df[dup_col] != '')]
                    if len(duplicates) > 0:
                        print(f"\n✅ 成功识别到 {len(duplicates)} 个重复项 (列: {dup_col})")
                    else:
                        print(f"\n❌ 未识别到重复项 (列: {dup_col})")
            else:
                print("未找到重复标记列")
        else:
            print("查重执行失败")
            
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

def main():
    """
    主测试函数
    """
    print("题库查重功能测试")
    print("测试序号465和647题目的重复检测")
    
    try:
        # 测试相似度计算
        test_similarity_calculation()
        
        # 测试重复检测
        test_duplicate_detection()
        
        # 测试完整查重流程
        test_find_duplicates()
        
        print("\n" + "=" * 60)
        print("测试完成")
        print("=" * 60)
        
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()