#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终验证脚本：模拟用户实际使用场景
测试新的智能匹配算法是否能正确识别用户提供的题目
"""

import sys
import os
import pandas as pd
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from find_duplicate import DuplicateChecker

def create_test_data():
    """创建测试数据，模拟用户的Excel文件"""
    
    # 创建包含用户题目的测试数据
    data = [
        {
            '序号': 465,
            '认定点代码': 'B-C-E-004',
            '题型代码': 'B（单选题）',
            '试题（题干）': '霍兰德职业兴趣理论将职业环境分为（    ）。',
            '试题（选项A）': '3种基本类型',
            '试题（选项B）': '6种典型类型',
            '试题（选项C）': '9种复合类型',
            '试题（选项D）': '12种专业类型',
            '试题（选项E）': '',
            '【图】及位置': '',
            '正确答案': 'B',
            '难度代码': '2（易）',
            '一致性代码': '5（好）',
            '解析': ''
        },
        {
            '序号': 647,
            '认定点代码': 'A-B-D-001',
            '题型代码': 'B（单选题）',
            '试题（题干）': '霍兰德职业兴趣理论将人格类型分为（    ）。',
            '试题（选项A）': '3种基本类型',
            '试题（选项B）': '9种复合类型',
            '试题（选项C）': '6种典型类型',
            '试题（选项D）': '12种专业类型',
            '试题（选项E）': '',
            '【图】及位置': '',
            '正确答案': 'C',
            '难度代码': '3（中）',
            '一致性代码': '5（好）'
        }
    ]
    
    return pd.DataFrame(data)

def test_duplicate_detection():
    """测试查重功能"""
    
    print("=== 最终验证：智能匹配算法测试 ===")
    print()
    
    # 创建测试数据
    df = create_test_data()
    
    print("测试数据：")
    print(f"题目1 (序号465): {df.iloc[0]['试题（题干）']}")
    print(f"选项: A.{df.iloc[0]['试题（选项A）']} B.{df.iloc[0]['试题（选项B）']} C.{df.iloc[0]['试题（选项C）']} D.{df.iloc[0]['试题（选项D）']}")
    print(f"正确答案: {df.iloc[0]['正确答案']}")
    print()
    print(f"题目2 (序号647): {df.iloc[1]['试题（题干）']}")
    print(f"选项: A.{df.iloc[1]['试题（选项A）']} B.{df.iloc[1]['试题（选项B）']} C.{df.iloc[1]['试题（选项C）']} D.{df.iloc[1]['试题（选项D）']}")
    print(f"正确答案: {df.iloc[1]['正确答案']}")
    print()
    
    # 创建查重器并配置
    checker = DuplicateChecker()
    
    # 配置查重参数（模拟用户设置）
    config = {
        'threshold': 80,  # 用户使用的80%阈值
        'mode': 'smart_match',  # 智能匹配模式
        'question_column': '试题（题干）',
        'option_columns': ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）']
    }
    
    checker.config.update(config)
    
    # 加载数据
    checker.table_a = df.copy()
    checker.table_b = df.copy()
    
    print("=== 开始查重检测 ===")
    
    # 计算相似度
    stem_sim, options_sim = checker.calculate_similarity(df.iloc[0], df.iloc[1])
    
    print(f"题干相似度: {stem_sim:.1f}%")
    print(f"选项相似度: {options_sim}")
    
    # 分析智能匹配逻辑
    valid_options_sim = [sim for sim in options_sim if sim > 0]
    avg_valid_options_sim = sum(valid_options_sim) / len(valid_options_sim) if valid_options_sim else 0
    high_sim_count = sum(1 for sim in valid_options_sim if sim >= 90)
    total_valid_options = len(valid_options_sim)
    
    print(f"\n=== 智能匹配分析 ===")
    print(f"有效选项数量: {total_valid_options}")
    print(f"有效选项平均相似度: {avg_valid_options_sim:.1f}%")
    print(f"高相似度选项数量(>=90%): {high_sim_count}")
    print(f"需要的最少高相似度选项: {max(2, total_valid_options * 0.6):.1f}")
    
    # 检查是否启用智能模式
    smart_mode_enabled = (high_sim_count >= max(2, total_valid_options * 0.6)) and avg_valid_options_sim >= 85
    print(f"启用智能模式: {smart_mode_enabled}")
    
    if smart_mode_enabled:
        smart_threshold = max(65, config['threshold'] * 0.8)
        print(f"智能题干阈值: {smart_threshold}%")
        print(f"题干达标: {stem_sim >= smart_threshold}")
    else:
        print("使用标准阈值")
        stem_ok = stem_sim >= config['threshold']
        valid_options_ok = all(sim >= config['threshold'] for sim in valid_options_sim)
        print(f"题干达标: {stem_ok}")
        print(f"有效选项达标: {valid_options_ok}")
    
    # 最终判断
    is_duplicate = checker.is_duplicate(stem_sim, options_sim)
    
    print(f"\n=== 最终结果 ===")
    print(f"是否重复: {is_duplicate}")
    
    if is_duplicate:
        print("✅ 成功！新的智能匹配算法正确识别了这两道题目为重复")
        print("   原因：选项内容完全相同（仅顺序不同），智能算法启用了降低的题干阈值")
    else:
        print("❌ 失败！算法未能识别这两道题目为重复")
    
    return is_duplicate

def test_full_workflow():
    """测试完整的查重工作流程"""
    
    print("\n=== 完整工作流程测试 ===")
    
    # 创建测试数据
    df = create_test_data()
    
    # 保存为临时Excel文件
    test_file = 'd:\\90-find_duplicate_data\\test_data.xlsx'
    df.to_excel(test_file, index=False)
    
    print(f"测试数据已保存到: {test_file}")
    
    # 创建查重器
    checker = DuplicateChecker()
    
    # 配置参数
    config = {
        'threshold': 80,
        'mode': 'smart_match',
        'question_col': '试题（题干）',
        'option_cols': ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）']
    }
    
    checker.config.update(config)
    
    # 加载数据文件
    success = checker.load_data(test_file)
    
    if success:
        print("✅ 数据加载成功")
        
        # 执行查重
        match_success = checker.find_duplicates()
        
        if match_success:
            print("✅ 查重执行成功")
            
            # 检查结果
            duplicate_col = f'重复标记_{config["threshold"]}%'
            if duplicate_col in checker.df.columns:
                duplicates = checker.df[checker.df[duplicate_col] == '重复']
                print(f"发现重复项数量: {len(duplicates)}")
                
                if len(duplicates) > 0:
                    print("✅ 成功识别重复题目！")
                    return True
                else:
                    print("❌ 未识别到重复题目")
                    return False
            else:
                print(f"❌ 未找到重复标记列: {duplicate_col}")
                return False
        else:
            print("❌ 查重执行失败")
            return False
    else:
        print("❌ 数据加载失败")
        return False

if __name__ == '__main__':
    print("开始最终验证...")
    print("=" * 60)
    
    # 测试基本查重逻辑
    basic_test_result = test_duplicate_detection()
    
    # 测试完整工作流程
    workflow_test_result = test_full_workflow()
    
    print("\n" + "=" * 60)
    print("=== 验证总结 ===")
    print(f"基本查重逻辑测试: {'✅ 通过' if basic_test_result else '❌ 失败'}")
    print(f"完整工作流程测试: {'✅ 通过' if workflow_test_result else '❌ 失败'}")
    
    if basic_test_result and workflow_test_result:
        print("\n🎉 所有测试通过！新的智能匹配算法工作正常")
        print("用户现在可以使用最新的可执行文件来正确识别重复题目了")
    else:
        print("\n⚠️  部分测试失败，需要进一步检查")