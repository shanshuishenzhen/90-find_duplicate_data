#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试相似度计算修复
验证修复后的算法能否正确识别用户提供的相似数据
"""

import pandas as pd
from find_duplicate import DuplicateChecker
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_user_data_similarity():
    """
    测试用户提供的两行数据的相似度计算
    """
    print("=" * 80)
    print("测试用户提供的相似数据")
    print("=" * 80)
    
    # 创建测试数据
    data = {
        '序号': [1, 2],
        '认定点代码': ['A-A-A-001', 'A-A-A-001'],
        '题型代码': ['C（判断题）', 'C（判断题）'],
        '题号': ['', ''],
        '试题（题干）': [
            '"对待服务对象不以貌取人，秉公办事"属于办事公道的具体要求内容。（  ）',
            '"对待服务对象不以貌取人，秉公办事"属于办事公道的具体要求内容。'
        ],
        '试题（选项A）': ['正确', '正确'],
        '试题（选项B）': ['错误', '错误'],
        '试题（选项C）': ['', ''],
        '试题（选项D）': ['', ''],
        '试题（选项E）': ['', ''],
        '【图】及位置': ['', ''],
        '正确答案': ['A', 'A'],
        '难度代码': ['2（易）', '2（易）'],
        '一致性代码': ['5（好）', '5（好）']
    }
    
    df = pd.DataFrame(data)
    
    # 创建查重器
    config = {
        'threshold': 80,
        'mode': 'smart_match',
        'type_col': '题型代码',
        'stem_col': '试题（题干）',
        'option_cols': ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）'],
        'answer_col': '正确答案'
    }
    
    checker = DuplicateChecker(config)
    
    # 计算相似度
    row1 = df.iloc[0]
    row2 = df.iloc[1]
    
    print("\n第一行数据:")
    print(f"题型代码: {row1['题型代码']}")
    print(f"题干: {row1['试题（题干）']}")
    print(f"选项A: {row1['试题（选项A）']}")
    print(f"选项B: {row1['试题（选项B）']}")
    print(f"正确答案: {row1['正确答案']}")
    
    print("\n第二行数据:")
    print(f"题型代码: {row2['题型代码']}")
    print(f"题干: {row2['试题（题干）']}")
    print(f"选项A: {row2['试题（选项A）']}")
    print(f"选项B: {row2['试题（选项B）']}")
    print(f"正确答案: {row2['正确答案']}")
    
    # 计算相似度
    stem_sim, options_sim = checker.calculate_similarity(row1, row2)
    
    print("\n相似度计算结果:")
    print(f"题干相似度: {stem_sim:.2f}%")
    print(f"选项相似度: {options_sim}")
    
    # 计算有效选项的平均相似度
    valid_options_sim = [sim for sim in options_sim if sim > 0]
    if valid_options_sim:
        avg_options_sim = sum(valid_options_sim) / len(valid_options_sim)
        print(f"有效选项平均相似度: {avg_options_sim:.2f}%")
        
        # 计算综合相似度
        combined_sim = stem_sim * 0.4 + avg_options_sim * 0.6
        print(f"综合相似度: {combined_sim:.2f}%")
    else:
        print("没有有效选项")
        combined_sim = stem_sim
        print(f"综合相似度（仅题干）: {combined_sim:.2f}%")
    
    # 判断是否匹配（实现匹配逻辑）
    threshold = config['threshold']
    mode = config['mode']
    
    if mode == 'smart_match':
        # 智能匹配模式：只考虑有效选项，忽略空选项
        valid_options_sim = [sim for sim in options_sim if sim > 0]
        
        if not valid_options_sim:
            # 如果没有有效选项（如判断题），只看题干
            is_match = stem_sim >= threshold
        else:
            # 计算有效选项的平均相似度
            avg_valid_options_sim = sum(valid_options_sim) / len(valid_options_sim)
            
            # 检查有效选项中高相似度选项的比例
            high_sim_count = sum(1 for sim in valid_options_sim if sim >= 90)
            total_valid_options = len(valid_options_sim)
            
            # 如果大部分有效选项都高度相似（>=90%），启用智能模式
            if (high_sim_count >= max(1, total_valid_options * 0.6)) and avg_valid_options_sim >= 85:
                # 降低题干阈值到70%或原阈值的80%，取较大值
                smart_threshold = max(70, threshold * 0.8)
                is_match = stem_sim >= smart_threshold
            else:
                # 使用标准阈值，但只要求有效选项达标
                valid_options_ok = all(sim >= threshold for sim in valid_options_sim)
                is_match = stem_sim >= threshold and valid_options_ok
    else:
        # 其他模式的简单实现
        is_match = stem_sim >= threshold and all(sim >= threshold for sim in options_sim if sim > 0)
    
    print(f"\n是否匹配（阈值{config['threshold']}%）: {is_match}")
    
    # 分析差异
    print("\n差异分析:")
    stem1 = row1['试题（题干）']
    stem2 = row2['试题（题干）']
    print(f"题干1长度: {len(stem1)}")
    print(f"题干2长度: {len(stem2)}")
    print(f"题干差异: '{stem1}' vs '{stem2}'")
    
    # 找出具体差异
    if stem1 != stem2:
        print("题干不完全相同，差异:")
        for i, (c1, c2) in enumerate(zip(stem1, stem2)):
            if c1 != c2:
                print(f"  位置{i}: '{c1}' vs '{c2}'")
        
        # 检查长度差异
        if len(stem1) != len(stem2):
            longer = stem1 if len(stem1) > len(stem2) else stem2
            shorter = stem2 if len(stem1) > len(stem2) else stem1
            extra_chars = longer[len(shorter):]
            print(f"  额外字符: '{extra_chars}'")
    
    return combined_sim, is_match

def test_edge_cases():
    """
    测试边界情况
    """
    print("\n" + "=" * 80)
    print("测试边界情况")
    print("=" * 80)
    
    # 测试1: 题型代码不同
    print("\n测试1: 题型代码不同")
    data1 = {
        '题型代码': ['A（单选题）', 'C（判断题）'],
        '试题（题干）': ['相同题干', '相同题干'],
        '试题（选项A）': ['选项A', '选项A'],
        '试题（选项B）': ['选项B', '选项B'],
        '试题（选项C）': ['', ''],
        '试题（选项D）': ['', ''],
        '试题（选项E）': ['', ''],
        '正确答案': ['A', 'A']
    }
    
    df1 = pd.DataFrame(data1)
    config = {
        'threshold': 80,
        'mode': 'smart_match',
        'type_col': '题型代码',
        'stem_col': '试题（题干）',
        'option_cols': ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）'],
        'answer_col': '正确答案'
    }
    
    checker = DuplicateChecker(config)
    stem_sim, options_sim = checker.calculate_similarity(df1.iloc[0], df1.iloc[1])
    print(f"题干相似度: {stem_sim:.2f}% (应该为0，因为题型代码不同)")
    
    # 判断是否匹配
    is_match = stem_sim >= config['threshold'] and all(sim >= config['threshold'] for sim in options_sim if sim > 0)
    print(f"是否匹配: {is_match}")
    
    # 测试2: 正确答案不同
    print("\n测试2: 正确答案不同")
    data2 = {
        '题型代码': ['C（判断题）', 'C（判断题）'],
        '试题（题干）': ['相同题干', '相同题干'],
        '试题（选项A）': ['正确', '正确'],
        '试题（选项B）': ['错误', '错误'],
        '试题（选项C）': ['', ''],
        '试题（选项D）': ['', ''],
        '试题（选项E）': ['', ''],
        '正确答案': ['A', 'B']
    }
    
    df2 = pd.DataFrame(data2)
    stem_sim, options_sim = checker.calculate_similarity(df2.iloc[0], df2.iloc[1])
    print(f"题干相似度: {stem_sim:.2f}% (应该降低20%，因为正确答案不同)")
    
    # 判断是否匹配
    is_match = stem_sim >= config['threshold'] and all(sim >= config['threshold'] for sim in options_sim if sim > 0)
    print(f"是否匹配: {is_match}")

if __name__ == "__main__":
    # 运行测试
    combined_sim, is_match = test_user_data_similarity()
    test_edge_cases()
    
    print("\n" + "=" * 80)
    print("测试总结")
    print("=" * 80)
    print(f"用户数据综合相似度: {combined_sim:.2f}%")
    print(f"是否匹配: {is_match}")
    
    if combined_sim >= 80:
        print("✅ 修复成功！相似度计算正常")
    else:
        print("❌ 仍有问题，需要进一步调试")