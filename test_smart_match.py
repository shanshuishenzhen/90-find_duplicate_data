#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试smart_match模式的效果
验证智能匹配模式对用户提供的两道题目的识别效果
"""

import pandas as pd
from find_duplicate import DuplicateChecker
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_smart_match_mode():
    """
    测试smart_match模式的效果
    """
    print("=" * 80)
    print("测试smart_match模式的效果")
    print("=" * 80)
    
    # 创建测试数据 - 用户提供的两道题目
    test_data = {
        '题干': [
            '下列哪项不是影响职业环境适应的因素？',
            '下列哪项不是影响人格类型适应的因素？'
        ],
        'A': [
            '个人兴趣和能力',
            '工作环境和氛围'
        ],
        'B': [
            '工作环境和氛围',
            '个人兴趣和能力'
        ],
        'C': [
            '社会支持系统',
            '社会支持系统'
        ],
        'D': [
            '经济收入水平',
            '经济收入水平'
        ],
        '答案': ['A', 'B']
    }
    
    df = pd.DataFrame(test_data)
    print("测试数据:")
    print(df.to_string(index=False))
    print("\n" + "="*50)
    
    # 测试不同模式和阈值的效果
    modes = ['full', 'smart_match']
    thresholds = [70, 75, 80, 85, 90]
    
    row1 = df.iloc[0]
    row2 = df.iloc[1]
    
    print("\n题目1:")
    print(f"题干: {row1['题干']}")
    print(f"选项: A={row1['A']}, B={row1['B']}, C={row1['C']}, D={row1['D']}")
    print(f"答案: {row1['答案']}")
    
    print("\n题目2:")
    print(f"题干: {row2['题干']}")
    print(f"选项: A={row2['A']}, B={row2['B']}, C={row2['C']}, D={row2['D']}")
    print(f"答案: {row2['答案']}")
    
    print("\n" + "="*80)
    print("不同模式和阈值下的重复判定结果:")
    print("="*80)
    
    for mode in modes:
        print(f"\n【{mode.upper()}模式】")
        print("-" * 40)
        
        for threshold in thresholds:
            # 配置查重器
            config = {
                'stem_col': '题干',
                'option_cols': ['A', 'B', 'C', 'D'],
                'answer_col': '答案',
                'threshold': threshold,
                'mode': mode
            }
            
            checker = DuplicateChecker(config)
            
            # 计算相似度
            stem_sim, options_sim = checker.calculate_similarity(row1, row2)
            
            # 判断是否重复
            is_dup = checker.is_duplicate(stem_sim, options_sim)
            
            # 计算平均选项相似度
            avg_options_sim = sum(options_sim) / len(options_sim) if options_sim else 0
            
            # 显示结果
            status = "✓ 重复" if is_dup else "✗ 不重复"
            print(f"阈值 {threshold:2d}%: {status:8s} (题干:{stem_sim:5.1f}%, 选项平均:{avg_options_sim:5.1f}%)")
            
            # 如果是smart_match模式且选项相似度很高，显示智能阈值
            if mode == 'smart_match' and avg_options_sim >= 95:
                smart_threshold = max(70, threshold * 0.875)
                print(f"          智能阈值: {smart_threshold:.1f}% (原阈值:{threshold}% × 0.875 = {threshold * 0.875:.1f}%)")
    
    print("\n" + "="*80)
    print("详细相似度分析:")
    print("="*80)
    
    # 使用smart_match模式进行详细分析
    config = {
        'stem_col': '题干',
        'option_cols': ['A', 'B', 'C', 'D'],
        'answer_col': '答案',
        'threshold': 80,
        'mode': 'smart_match'
    }
    
    checker = DuplicateChecker(config)
    stem_sim, options_sim = checker.calculate_similarity(row1, row2)
    
    print(f"题干相似度: {stem_sim:.2f}%")
    print(f"选项相似度: {[f'{sim:.2f}%' for sim in options_sim]}")
    print(f"平均选项相似度: {sum(options_sim)/len(options_sim):.2f}%")
    
    # 分析智能匹配逻辑
    avg_options_sim = sum(options_sim) / len(options_sim)
    if avg_options_sim >= 95:
        smart_threshold = max(70, 80 * 0.875)
        print(f"\n智能匹配分析:")
        print(f"- 选项平均相似度 {avg_options_sim:.1f}% >= 95%，触发智能匹配")
        print(f"- 智能题干阈值: max(70%, 80% × 0.875) = {smart_threshold:.1f}%")
        print(f"- 题干相似度 {stem_sim:.1f}% {'≥' if stem_sim >= smart_threshold else '<'} {smart_threshold:.1f}%")
        print(f"- 结果: {'重复' if stem_sim >= smart_threshold else '不重复'}")
    else:
        print(f"\n标准匹配分析:")
        print(f"- 选项平均相似度 {avg_options_sim:.1f}% < 95%，使用标准匹配")
        print(f"- 需要题干 ≥ 80% 且所有选项 ≥ 80%")
        print(f"- 结果: {'重复' if stem_sim >= 80 and all(sim >= 80 for sim in options_sim) else '不重复'}")
    
    # 对比传统方法和智能方法
    print("\n" + "="*80)
    print("传统方法 vs 智能方法选项匹配对比:")
    print("="*80)
    
    traditional_options_sim = checker._calculate_options_similarity_traditional(row1, row2)
    smart_options_sim = checker._calculate_options_similarity_smart(row1, row2)
    
    print(f"传统方法选项相似度: {[f'{sim:.1f}%' for sim in traditional_options_sim]}")
    print(f"传统方法平均相似度: {sum(traditional_options_sim)/len(traditional_options_sim):.1f}%")
    print(f"智能方法选项相似度: {[f'{sim:.1f}%' for sim in smart_options_sim]}")
    print(f"智能方法平均相似度: {sum(smart_options_sim)/len(smart_options_sim):.1f}%")
    
    improvement = sum(smart_options_sim)/len(smart_options_sim) - sum(traditional_options_sim)/len(traditional_options_sim)
    print(f"\n改进效果: +{improvement:.1f}% 相似度提升")
    
    return stem_sim, options_sim

if __name__ == "__main__":
    test_smart_match_mode()