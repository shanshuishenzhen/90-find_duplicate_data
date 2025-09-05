#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查用户实际使用的检测模式和结果分析

功能:
1. 分析用户的实际数据文件
2. 模拟不同检测模式的结果
3. 确认用户使用的检测模式
4. 提供正确使用指导
"""

import pandas as pd
import os
from pathlib import Path
from find_duplicate import DuplicateChecker, DEFAULT_CONFIG

def analyze_user_data():
    """
    分析用户数据文件和检测模式
    """
    print("=== 用户数据和检测模式分析 ===")
    
    # 用户原始文件路径
    user_file = "uploads/RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    if not os.path.exists(user_file):
        print(f"错误：找不到用户文件 {user_file}")
        return
    
    print(f"\n1. 读取用户文件: {user_file}")
    
    try:
        # 读取用户数据
        df = pd.read_excel(user_file, engine='openpyxl')
        print(f"   - 总行数: {len(df)}")
        print(f"   - 列数: {len(df.columns)}")
        
        # 显示列名
        print(f"\n2. 数据列名:")
        for i, col in enumerate(df.columns, 1):
            print(f"   {i:2d}. {col}")
        
        # 检查是否有重复标记列（判断用户使用的模式）
        repeat_cols = [col for col in df.columns if '重复标记' in col]
        detail_cols = [col for col in df.columns if '相似度详情' in col or '详情' in col]
        
        print(f"\n3. 检测到的结果列:")
        if repeat_cols:
            for col in repeat_cols:
                print(f"   - 重复标记列: {col}")
        if detail_cols:
            for col in detail_cols:
                print(f"   - 详情列: {col}")
        
        if not repeat_cols:
            print("   - 未发现重复标记列，可能是原始文件")
            return
        
        # 分析重复标记列，推断使用的检测模式
        main_repeat_col = repeat_cols[0]  # 使用第一个重复标记列
        
        # 统计重复情况
        duplicate_rows = df[df[main_repeat_col] == '重复']
        print(f"\n4. 查重结果统计:")
        print(f"   - 重复题目数: {len(duplicate_rows)}")
        print(f"   - 重复率: {len(duplicate_rows)/len(df)*100:.2f}%")
        
        # 检查序号465和647
        print(f"\n5. 检查序号465和647的处理情况:")
        
        # 查找序号列
        seq_col = None
        for col in df.columns:
            if '序号' in col or 'ID' in col or col.lower() in ['id', 'index', 'no']:
                seq_col = col
                break
        
        if seq_col:
            print(f"   - 序号列: {seq_col}")
            
            # 查找序号465和647
            row_465 = df[df[seq_col] == 465]
            row_647 = df[df[seq_col] == 647]
            
            if not row_465.empty:
                status_465 = row_465.iloc[0][main_repeat_col] if main_repeat_col in row_465.columns else '未知'
                print(f"   - 序号465状态: {status_465}")
                if detail_cols and detail_cols[0] in row_465.columns:
                    detail_465 = row_465.iloc[0][detail_cols[0]]
                    print(f"     详情: {detail_465}")
            else:
                print(f"   - 未找到序号465")
            
            if not row_647.empty:
                status_647 = row_647.iloc[0][main_repeat_col] if main_repeat_col in row_647.columns else '未知'
                print(f"   - 序号647状态: {status_647}")
                if detail_cols and detail_cols[0] in row_647.columns:
                    detail_647 = row_647.iloc[0][detail_cols[0]]
                    print(f"     详情: {detail_647}")
            else:
                print(f"   - 未找到序号647")
        else:
            print(f"   - 未找到序号列，无法定位具体题目")
        
        # 推断检测模式
        print(f"\n6. 推断用户使用的检测模式:")
        
        # 从重复标记列名推断模式
        if '80%' in main_repeat_col:
            threshold = 80
            print(f"   - 相似度阈值: {threshold}%")
        else:
            threshold = "未知"
            print(f"   - 相似度阈值: {threshold}")
        
        # 检查是否有智能匹配的特征
        if detail_cols:
            sample_detail = df[df[main_repeat_col] == '重复']
            if not sample_detail.empty and detail_cols[0] in sample_detail.columns:
                detail_sample = sample_detail.iloc[0][detail_cols[0]]
                print(f"   - 详情样例: {detail_sample}")
                
                if '智能阈值' in str(detail_sample) or 'smart' in str(detail_sample).lower():
                    print(f"   - 推断模式: 智能匹配 (smart_match)")
                elif '题干' in str(detail_sample) and '选项' in str(detail_sample):
                    print(f"   - 推断模式: 题干+选项 (full)")
                elif '选项' in str(detail_sample):
                    print(f"   - 推断模式: 仅选项 (options_only)")
                elif '题干' in str(detail_sample):
                    print(f"   - 推断模式: 仅题干 (question_only)")
                else:
                    print(f"   - 推断模式: 未知")
        
    except Exception as e:
        print(f"错误：读取文件失败 - {e}")

def test_smart_match_on_user_data():
    """
    在用户数据上测试智能匹配模式
    """
    print(f"\n\n=== 在用户数据上测试智能匹配模式 ===")
    
    user_file = "uploads/RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    if not os.path.exists(user_file):
        print(f"错误：找不到用户文件 {user_file}")
        return
    
    try:
        # 创建查重器
        checker = DuplicateChecker()
        
        # 测试智能匹配模式
        print(f"\n1. 使用智能匹配模式 (smart_match) 80%阈值测试:")
        
        result = checker.find_duplicates(
            input_path=user_file,
            output_path="test_user_smart_match.xlsx",
            threshold=80,
            mode="smart_match"
        )
        
        print(f"   - 总题目数: {result['total_rows']}")
        print(f"   - 重复题目数: {result['duplicate_rows']}")
        print(f"   - 重复对数: {result['duplicate_pairs']}")
        print(f"   - 重复率: {result['duplicate_rate']}")
        
        # 检查结果文件中序号465和647的情况
        if os.path.exists("test_user_smart_match.xlsx"):
            df_result = pd.read_excel("test_user_smart_match.xlsx", engine='openpyxl')
            
            # 查找序号列
            seq_col = None
            for col in df_result.columns:
                if '序号' in col or 'ID' in col or col.lower() in ['id', 'index', 'no']:
                    seq_col = col
                    break
            
            if seq_col:
                print(f"\n2. 智能匹配结果中序号465和647的状态:")
                
                # 查找重复标记列
                repeat_col = None
                for col in df_result.columns:
                    if '重复标记' in col:
                        repeat_col = col
                        break
                
                if repeat_col:
                    row_465 = df_result[df_result[seq_col] == 465]
                    row_647 = df_result[df_result[seq_col] == 647]
                    
                    if not row_465.empty:
                        status_465 = row_465.iloc[0][repeat_col]
                        print(f"   - 序号465: {status_465}")
                    
                    if not row_647.empty:
                        status_647 = row_647.iloc[0][repeat_col]
                        print(f"   - 序号647: {status_647}")
            
            # 清理临时文件
            os.remove("test_user_smart_match.xlsx")
            print(f"\n   (已清理临时文件)")
        
    except Exception as e:
        print(f"错误：智能匹配测试失败 - {e}")

def provide_usage_guidance():
    """
    提供正确使用指导
    """
    print(f"\n\n=== 正确使用智能匹配功能的指导 ===")
    
    print(f"\n1. 检测模式说明:")
    print(f"   - 仅题干 (question_only): 只比较题干内容")
    print(f"   - 仅选项 (options_only): 只比较选项内容")
    print(f"   - 题干+选项 (full): 题干和选项都必须相似")
    print(f"   - 智能匹配 (smart_match): 根据选项相似度智能调整题干阈值")
    
    print(f"\n2. 智能匹配模式的优势:")
    print(f"   - 能识别选项内容相同但顺序不同的题目")
    print(f"   - 当选项高度相似时，会降低题干的判断阈值")
    print(f"   - 适合识别题干略有差异但本质相同的题目")
    
    print(f"\n3. 如何在GUI中选择智能匹配模式:")
    print(f"   - 打开题库查重工具")
    print(f"   - 在'参数配置'区域找到'检测模式'下拉框")
    print(f"   - 选择'智能匹配'选项")
    print(f"   - 设置合适的相似度阈值（建议80%）")
    print(f"   - 点击'开始查重'")
    
    print(f"\n4. 针对序号465和647题目的建议:")
    print(f"   - 这两道题目题干高度相似，选项内容相同但顺序不同")
    print(f"   - 使用智能匹配模式能够正确识别它们为重复题目")
    print(f"   - 如果使用其他模式可能无法识别")

if __name__ == "__main__":
    # 执行分析
    analyze_user_data()
    test_smart_match_on_user_data()
    provide_usage_guidance()
    
    print(f"\n\n=== 分析完成 ===")