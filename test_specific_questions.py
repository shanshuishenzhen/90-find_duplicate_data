#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专门测试序号465和647题目的智能匹配功能
"""

import pandas as pd
import os
import tempfile
from find_duplicate import DuplicateChecker

def create_test_data():
    """创建包含序号465和647题目的测试数据"""
    
    # 根据用户实际数据创建测试数据
    test_data = {
        '序号': [465, 647],
        '试题（题干）': [
            '霍兰德职业兴趣理论将职业环境分为（    ）。',
            '霍兰德职业兴趣理论将人格类型分为（    ）。'
        ],
        '试题（选项A）': [
            '3种基本类型',
            '3种基本类型'
        ],
        '试题（选项B）': [
            '6种典型类型',
            '9种复合类型'
        ],
        '试题（选项C）': [
            '9种复合类型',
            '6种典型类型'
        ],
        '试题（选项D）': [
            '12种专业类型',
            '12种专业类型'
        ],
        '试题（选项E）': [
            '',
            ''
        ],
        '题型代码': ['B（单选题）', 'B（单选题）'],
        '正确答案': ['B', 'C']
    }
    
    df = pd.DataFrame(test_data)
    return df

def test_smart_match_algorithm():
    """测试智能匹配算法对这两道题目的识别效果"""
    print("=== 测试智能匹配算法 ===")
    
    # 创建测试数据
    test_df = create_test_data()
    print("创建的测试数据:")
    print(test_df)
    
    # 保存为临时Excel文件
    temp_file = 'temp_test_data.xlsx'
    test_df.to_excel(temp_file, index=False)
    print(f"\n测试数据已保存到: {temp_file}")
    
    # 测试不同的配置
    test_configs = [
        {'mode': 'smart_match', 'threshold': 70, 'description': '智能匹配模式，70%阈值'},
        {'mode': 'smart_match', 'threshold': 75, 'description': '智能匹配模式，75%阈值'},
        {'mode': 'smart_match', 'threshold': 80, 'description': '智能匹配模式，80%阈值'},
        {'mode': 'full', 'threshold': 70, 'description': '完整匹配模式，70%阈值'},
        {'mode': 'full', 'threshold': 80, 'description': '完整匹配模式，80%阈值'},
        {'mode': 'options_only', 'threshold': 80, 'description': '仅选项匹配模式，80%阈值'}
    ]
    
    for config in test_configs:
        print(f"\n{'='*50}")
        print(f"测试配置: {config['description']}")
        print(f"{'='*50}")
        
        try:
            # 创建查重器实例
            checker = DuplicateChecker(config)
            
            # 加载测试数据
            if checker.load_data(temp_file):
                print(f"✓ 数据加载成功，共{len(checker.df)}行")
                
                # 执行查重
                if checker.find_duplicates():
                    summary = checker.get_summary()
                    print(f"✓ 查重执行成功")
                    print(f"  总行数: {summary['total_rows']}")
                    print(f"  重复行数: {summary['duplicate_rows']}")
                    print(f"  重复对数: {summary['duplicate_pairs']}")
                    print(f"  重复率: {summary['duplicate_rate']}")
                    
                    # 检查具体的重复标记
                    repeat_col = f'重复标记_{config["threshold"]}%'
                    detail_col = f'相似度详情_{config["threshold"]}%'
                    
                    if repeat_col in checker.df.columns:
                        print(f"\n重复标记详情:")
                        for idx, row in checker.df.iterrows():
                            seq_num = row['序号']
                            repeat_status = row[repeat_col]
                            detail_info = row[detail_col] if detail_col in checker.df.columns else '无详情'
                            print(f"  序号{seq_num}: {repeat_status}")
                            if pd.notna(detail_info) and detail_info != '无详情':
                                print(f"    详情: {detail_info}")
                    
                    # 保存结果
                    output_file = f'test_result_{config["mode"]}_{config["threshold"]}.xlsx'
                    if checker.save_results(output_file):
                        print(f"✓ 结果已保存: {output_file}")
                    
                    # 如果发现重复，显示详细信息
                    if summary['duplicate_pairs'] > 0:
                        print(f"\n🎉 成功识别到重复题目！")
                        print(f"   配置: {config['description']}")
                        print(f"   重复对数: {summary['duplicate_pairs']}")
                    else:
                        print(f"\n❌ 未识别到重复题目")
                        print(f"   配置: {config['description']}")
                        
                else:
                    print(f"❌ 查重执行失败")
            else:
                print(f"❌ 数据加载失败")
                
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
    
    # 清理临时文件
    try:
        if os.path.exists(temp_file):
            os.remove(temp_file)
            print(f"\n临时文件已清理: {temp_file}")
    except:
        pass

def analyze_question_similarity():
    """分析两道题目的相似性"""
    print("\n=== 题目相似性分析 ===")
    
    question1 = {
        '题干': '霍兰德职业兴趣理论将职业环境分为（    ）。',
        '选项A': '3种基本类型',
        '选项B': '6种典型类型', 
        '选项C': '9种复合类型',
        '选项D': '12种专业类型'
    }
    
    question2 = {
        '题干': '霍兰德职业兴趣理论将人格类型分为（    ）。',
        '选项A': '3种基本类型',
        '选项B': '9种复合类型',
        '选项C': '6种典型类型', 
        '选项D': '12种专业类型'
    }
    
    print("题目1 (序号465):")
    for key, value in question1.items():
        print(f"  {key}: {value}")
    
    print("\n题目2 (序号647):")
    for key, value in question2.items():
        print(f"  {key}: {value}")
    
    print("\n相似性分析:")
    print("1. 题干相似度: 很高 (只有'职业环境'和'人格类型'的差异)")
    print("2. 选项内容: 完全相同，但顺序不同")
    print("   - A选项: 相同")
    print("   - B选项: 题目1的B = 题目2的C")
    print("   - C选项: 题目1的C = 题目2的B")
    print("   - D选项: 相同")
    print("3. 这是典型的'选项顺序不同但内容相同'的重复题目")
    print("4. 智能匹配模式应该能够识别这种情况")

if __name__ == "__main__":
    print("开始测试序号465和647题目的智能匹配功能...")
    
    # 分析题目相似性
    analyze_question_similarity()
    
    # 测试智能匹配算法
    test_smart_match_algorithm()
    
    print("\n测试完成！")