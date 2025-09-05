#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
最终验证测试
验证修复后的查重功能是否能正确识别用户提供的题目
"""

import pandas as pd
from find_duplicate import DuplicateChecker
import os

def create_user_test_data():
    """
    创建用户提供的测试数据
    """
    # 用户提供的原始数据
    user_data = {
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
    
    df = pd.DataFrame(user_data)
    test_file = 'user_test_data.xlsx'
    df.to_excel(test_file, index=False)
    return test_file, df

def test_all_modes_and_thresholds(test_file):
    """
    测试所有模式和阈值组合
    """
    print("=== 全面测试结果 ===")
    print("="*80)
    
    modes = [
        ('full', '完整匹配'),
        ('question_only', '仅题干'),
        ('options_only', '仅选项'),
        ('smart_match', '智能匹配')
    ]
    
    thresholds = [70, 75, 80, 85, 90]
    
    results = []
    
    for mode_key, mode_name in modes:
        print(f"\n【{mode_name}模式】")
        print("-" * 50)
        
        for threshold in thresholds:
            try:
                config = {
                    'threshold': threshold,
                    'mode': mode_key
                }
                
                checker = DuplicateChecker(config)
                
                if not checker.load_data(test_file):
                    print(f"  {threshold}%: 数据加载失败")
                    continue
                
                if not checker.find_duplicates():
                    print(f"  {threshold}%: 查重执行失败")
                    continue
                
                summary = checker.get_summary()
                duplicate_pairs = summary.get('duplicate_pairs', 0)
                
                status = "✓ 识别为重复" if duplicate_pairs > 0 else "✗ 未识别为重复"
                print(f"  {threshold}%: {status}")
                
                results.append({
                    '模式': mode_name,
                    '阈值': f"{threshold}%",
                    '结果': "重复" if duplicate_pairs > 0 else "不重复",
                    '状态': "✓" if duplicate_pairs > 0 else "✗"
                })
                
                # 如果识别为重复，显示详细信息
                if duplicate_pairs > 0:
                    for i, j, similarity in checker.results:
                        row1 = checker.df.iloc[i]
                        row2 = checker.df.iloc[j]
                        stem_sim, options_sim = checker.calculate_similarity(row1, row2)
                        avg_options_sim = sum(options_sim) / len(options_sim) if options_sim else 0
                        
                        print(f"    详情: 题干{stem_sim:.1f}% 选项{avg_options_sim:.1f}% 综合{similarity:.1f}%")
                        
                        if mode_key == 'smart_match' and avg_options_sim >= 95:
                            smart_threshold = max(70, threshold * 0.875)
                            print(f"    智能阈值: {smart_threshold:.1f}% (选项{avg_options_sim:.1f}%≥95%)")
                
            except Exception as e:
                print(f"  {threshold}%: 测试失败 - {e}")
                results.append({
                    '模式': mode_name,
                    '阈值': f"{threshold}%",
                    '结果': "错误",
                    '状态': "✗"
                })
    
    # 生成结果汇总表
    print("\n" + "="*80)
    print("测试结果汇总表")
    print("="*80)
    
    df_results = pd.DataFrame(results)
    
    # 创建透视表
    pivot_table = df_results.pivot(index='模式', columns='阈值', values='状态')
    
    print("\n模式\阈值", end="")
    for threshold in [70, 75, 80, 85, 90]:
        print(f"\t{threshold}%", end="")
    print()
    
    for mode_name in ['完整匹配', '仅题干', '仅选项', '智能匹配']:
        print(f"{mode_name}", end="")
        for threshold in [70, 75, 80, 85, 90]:
            threshold_str = f"{threshold}%"
            if mode_name in pivot_table.index and threshold_str in pivot_table.columns:
                status = pivot_table.loc[mode_name, threshold_str]
                print(f"\t{status}", end="")
            else:
                print(f"\t-", end="")
        print()
    
    return results

def generate_recommendation(results):
    """
    生成推荐设置
    """
    print("\n" + "="*80)
    print("推荐设置")
    print("="*80)
    
    # 找出能识别重复的最低阈值
    smart_match_success = []
    for result in results:
        if result['模式'] == '智能匹配' and result['结果'] == '重复':
            threshold = int(result['阈值'].replace('%', ''))
            smart_match_success.append(threshold)
    
    if smart_match_success:
        min_threshold = min(smart_match_success)
        print(f"\n✓ 推荐使用【智能匹配】模式")
        print(f"✓ 最低有效阈值：{min_threshold}%")
        print(f"✓ 建议阈值范围：{min_threshold}%-85%")
        
        print(f"\n使用建议：")
        print(f"• 对于序号465和647这类题目，使用智能匹配模式能够正确识别")
        print(f"• 智能匹配模式会自动处理选项顺序不同的情况")
        print(f"• 当选项相似度≥95%时，会自动降低题干阈值要求")
        print(f"• 推荐在GUI中选择'智能匹配'模式，阈值设置为80%")
    else:
        print("\n✗ 警告：所有测试均未能识别这两道题目为重复")
        print("✗ 请检查算法实现或数据格式")

def main():
    """
    主测试函数
    """
    print("题库查重工具 v2.0 - 最终验证测试")
    print("="*80)
    
    # 创建测试数据
    test_file, df = create_user_test_data()
    print(f"测试数据已创建：{test_file}")
    
    print(f"\n测试题目：")
    print(f"465: {df.iloc[0]['试题（题干）']}")
    print(f"647: {df.iloc[1]['试题（题干）']}")
    
    # 执行全面测试
    results = test_all_modes_and_thresholds(test_file)
    
    # 生成推荐
    generate_recommendation(results)
    
    print(f"\n" + "="*80)
    print(f"可执行文件位置：{os.path.abspath('dist/题库查重工具_v2.0.exe')}")
    print(f"使用说明文档：{os.path.abspath('使用说明_v2.0.md')}")
    print(f"测试完成！")
    print("="*80)

if __name__ == '__main__':
    main()