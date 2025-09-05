import pandas as pd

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

# 创建DataFrame
df = pd.DataFrame(test_data)

# 保存为Excel文件
df.to_excel('test_questions.xlsx', index=False)
print('测试Excel文件已创建: test_questions.xlsx')
print(f'包含 {len(df)} 道题目')
print('\n题目内容:')
for i, row in df.iterrows():
    print(f"序号{row['序号']}: {row['试题（题干）']}")
    print(f"  选项A: {row['试题（选项A）']}")
    print(f"  选项B: {row['试题（选项B）']}")
    print(f"  选项C: {row['试题（选项C）']}")
    print(f"  选项D: {row['试题（选项D）']}")
    print()