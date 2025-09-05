#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试修复后的查重算法
验证序号465和647的题目是否能被正确识别为重复
"""

import pandas as pd
from find_duplicate import DuplicateChecker

def test_specific_questions():
    """
    测试特定的两道题目
    """
    print("=== 测试修复后的查重算法 ===")
    
    # 创建测试数据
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
    
    df = pd.DataFrame(test_data)
    
    # 保存测试数据
    test_file = 'test_data_fixed.xlsx'
    df.to_excel(test_file, index=False)
    print(f"测试数据已保存到: {test_file}")
    
    # 测试不同模式和阈值
    modes = ['full', 'smart_match']
    thresholds = [70, 75, 80, 85]
    
    for mode in modes:
        print(f"\n【{mode.upper()}模式测试】")
        print("="*50)
        
        for threshold in thresholds:
            print(f"\n阈值: {threshold}%")
            
            try:
                # 创建查重器
                config = {
                    'file_path': test_file,
                    'threshold': threshold,
                    'mode': mode
                }
                
                checker = DuplicateChecker(config)
                
                if not checker.load_data(test_file):
                    print(f"  数据加载失败")
                    continue
                
                # 执行查重
                if not checker.find_duplicates():
                    print(f"  查重执行失败")
                    continue
                
                # 获取结果摘要
                summary = checker.get_summary()
                duplicate_pairs = summary.get('duplicate_pairs', 0)
                
                print(f"  重复对数: {duplicate_pairs}")
                print(f"  是否识别为重复: {'是' if duplicate_pairs > 0 else '否'}")
                
                # 如果找到重复，显示详细信息
                if duplicate_pairs > 0:
                    results = checker.results
                    for i, j, similarity in results:
                        row1 = checker.df.iloc[i]
                        row2 = checker.df.iloc[j]
                        
                        # 计算详细相似度
                        stem_sim, options_sim = checker.calculate_similarity(row1, row2)
                        avg_options_sim = sum(options_sim) / len(options_sim) if options_sim else 0
                        
                        print(f"    序号{row1['序号']} vs 序号{row2['序号']}:")
                        print(f"      题干相似度: {stem_sim:.1f}%")
                        print(f"      选项相似度: {[f'{sim:.1f}%' for sim in options_sim]}")
                        print(f"      平均选项相似度: {avg_options_sim:.1f}%")
                        print(f"      综合相似度: {similarity:.1f}%")
                        
                        # 如果是smart_match模式，显示智能阈值信息
                        if mode == 'smart_match' and avg_options_sim >= 95:
                            smart_threshold = max(70, threshold * 0.875)
                            print(f"      智能阈值: {smart_threshold:.1f}% (原阈值:{threshold}% × 0.875 = {threshold * 0.875:.1f}%)")
                
            except Exception as e:
                print(f"  测试失败: {e}")
    
    print("\n" + "="*80)
    print("详细相似度分析:")
    print("="*80)
    
    # 详细分析两道题目的相似度
    try:
        checker = DuplicateChecker({'mode': 'smart_match', 'threshold': 80})
        checker.load_data(test_file)
        
        row1 = checker.df.iloc[0]  # 序号465
        row2 = checker.df.iloc[1]  # 序号647
        
        print(f"\n题目1 (序号{row1['序号']}):")
        print(f"题干: {row1['试题（题干）']}")
        print(f"选项A: {row1['试题（选项A）']}")
        print(f"选项B: {row1['试题（选项B）']}")
        print(f"选项C: {row1['试题（选项C）']}")
        print(f"选项D: {row1['试题（选项D）']}")
        print(f"答案: {row1['正确答案']}")
        
        print(f"\n题目2 (序号{row2['序号']}):")
        print(f"题干: {row2['试题（题干）']}")
        print(f"选项A: {row2['试题（选项A）']}")
        print(f"选项B: {row2['试题（选项B）']}")
        print(f"选项C: {row2['试题（选项C）']}")
        print(f"选项D: {row2['试题（选项D）']}")
        print(f"答案: {row2['正确答案']}")
        
        # 计算相似度
        stem_sim, options_sim = checker.calculate_similarity(row1, row2)
        avg_options_sim = sum(options_sim) / len(options_sim) if options_sim else 0
        
        print(f"\n相似度计算结果:")
        print(f"题干相似度: {stem_sim:.1f}%")
        print(f"选项A相似度: {options_sim[0]:.1f}%")
        print(f"选项B相似度: {options_sim[1]:.1f}%")
        print(f"选项C相似度: {options_sim[2]:.1f}%")
        print(f"选项D相似度: {options_sim[3]:.1f}%")
        print(f"平均选项相似度: {avg_options_sim:.1f}%")
        
        # 测试是否重复
        is_dup_full = checker.is_duplicate(stem_sim, options_sim)
        
        # 切换到smart_match模式测试
        checker.config['mode'] = 'smart_match'
        is_dup_smart = checker.is_duplicate(stem_sim, options_sim)
        
        print(f"\n重复判定结果:")
        print(f"Full模式 (80%阈值): {'是' if is_dup_full else '否'}")
        print(f"Smart_match模式 (80%阈值): {'是' if is_dup_smart else '否'}")
        
        if avg_options_sim >= 95:
            smart_threshold = max(70, 80 * 0.875)
            print(f"Smart_match智能阈值: {smart_threshold:.1f}% (选项相似度{avg_options_sim:.1f}% >= 95%)")
            print(f"题干是否达到智能阈值: {'是' if stem_sim >= smart_threshold else '否'} ({stem_sim:.1f}% >= {smart_threshold:.1f}%)")
        
    except Exception as e:
        print(f"详细分析失败: {e}")

if __name__ == '__main__':
    test_specific_questions()