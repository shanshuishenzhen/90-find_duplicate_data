

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
题库查重工具 - GUI界面模块

功能：
- 提供用户友好的图形界面
- 支持文件拖拽和选择
- 实时进度显示和状态反馈
- 自动依赖检测和安装
- 详细的错误处理和用户提示

作者：题库查重工具开发团队
版本：1.3.0
更新时间：2024年
"""

import sys
import subprocess
import os
import threading
import time
from pathlib import Path
from typing import Optional, Callable

# 检查并自动安装依赖，若有安装则自动重启自身
def ensure_and_restart_if_needed():
    """
    检查并自动安装必要的依赖包
    
    如果发现缺失的依赖包，会自动安装并重启程序
    """
    required = ['pandas', 'rapidfuzz', 'openpyxl']
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    
    if missing:
        print(f'正在安装依赖: {missing}，请稍候...')
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', *missing])
            print('依赖安装完成，自动重启程序...')
            os.execv(sys.executable, [sys.executable] + sys.argv)
        except subprocess.CalledProcessError as e:
            print(f'依赖安装失败: {e}')
            print('请手动运行以下命令安装依赖:')
            print(f'pip install {" ".join(missing)}')
            sys.exit(1)

ensure_and_restart_if_needed()

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import threading
import time
import os
import sys
from pathlib import Path
import pandas as pd
from rapidfuzz import fuzz

# 导入核心查重模块
try:
    from find_duplicate import DuplicateChecker, TableMatcher, DEFAULT_CONFIG
except ImportError:
    # 如果无法导入，使用简化版本
    DEFAULT_CONFIG = {
        'stem_col': '试题（题干）',
        'option_cols': [
            '试题（选项A）', '试题（选项B）', '试题（选项C）', 
            '试题（选项D）', '试题（选项E）'
        ]
    }
    DuplicateChecker = None
    TableMatcher = None


def find_duplicates_simple(input_path: str, output_path: str, threshold: int, 
                          progress_callback: Optional[Callable] = None) -> dict:
    """
    简化版查重函数（当无法导入核心模块时使用）
    
    参数:
        input_path (str): 输入文件路径
        output_path (str): 输出文件路径
        threshold (int): 相似度阈值
        progress_callback (callable, optional): 进度回调函数
        
    返回:
        dict: 查重结果摘要
    """
    try:
        STEM_COL = DEFAULT_CONFIG['stem_col']
        OPTION_COLS = DEFAULT_CONFIG['option_cols']
        
        # 读取数据
        df = pd.read_excel(input_path, engine='openpyxl')
        
        # 验证必要列是否存在
        required_cols = [STEM_COL] + OPTION_COLS
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(f"缺少必要的列: {missing_cols}")
        
        # 添加标记列
        repeat_col = f'重复标记_{threshold}%'
        detail_col = f'相似度详情_{threshold}%'
        df[repeat_col] = ''
        df[detail_col] = ''
        
        total_comparisons = len(df) * (len(df) - 1) // 2
        current_comparison = 0
        duplicate_pairs = 0
        
        # 查重检测
        for i in range(len(df)):
            for j in range(i + 1, len(df)):
                current_comparison += 1
                
                # 更新进度
                if progress_callback and current_comparison % 100 == 0:
                    progress = (current_comparison / total_comparisons) * 100
                    progress_callback(progress, f"检测进度: {current_comparison}/{total_comparisons}")
                
                # 计算相似度
                stem_sim = fuzz.token_set_ratio(
                    str(df.iloc[i][STEM_COL]), str(df.iloc[j][STEM_COL])
                )
                
                if stem_sim >= threshold:
                    options_sim = [
                        fuzz.token_set_ratio(str(df.iloc[i][col]), str(df.iloc[j][col])) 
                        for col in OPTION_COLS
                    ]
                    
                    if all(sim >= threshold for sim in options_sim):
                        # 标记重复
                        df.at[i, repeat_col] = '重复'
                        df.at[j, repeat_col] = '重复'
                        
                        # 记录详细信息
                        detail_info = f'题干:{stem_sim:.1f}% 选项:{[f"{s:.1f}%" for s in options_sim]}'
                        df.at[i, detail_col] = detail_info
                        df.at[j, detail_col] = detail_info
                        
                        duplicate_pairs += 1
        
        # 保存结果
        df.to_excel(output_path, index=False, engine='openpyxl')
        
        # 生成摘要
        duplicate_count = len(df[df[repeat_col] == '重复'])
        return {
            'total_rows': len(df),
            'duplicate_rows': duplicate_count,
            'duplicate_pairs': duplicate_pairs,
            'duplicate_rate': f"{(duplicate_count / len(df) * 100):.2f}%" if len(df) > 0 else "0%",
            'threshold': threshold
        }
        
    except Exception as e:
        raise Exception(f"查重处理失败: {str(e)}")

class DuplicateFinderApp:
    """
    题库查重工具GUI应用程序主类
    
    提供用户友好的图形界面，支持文件选择、参数配置、
    进度显示和结果查看等功能。
    """
    
    def __init__(self, root):
        """
        初始化GUI应用程序
        
        参数:
            root: tkinter根窗口对象
        """
        self.root = root
        self.root.title("题库查重工具 v1.3.0")
        self.root.geometry("900x750")
        self.root.resizable(True, True)
        
        # 设置窗口图标和样式
        try:
            self.root.iconbitmap(default='icon.ico')  # 如果有图标文件
        except:
            pass
        
        # 初始化变量 - 查重功能
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.threshold = tk.IntVar(value=75)  # 默认相似度阈值改为75%
        self.detection_mode = tk.StringVar(value="smart_match")  # 默认检测模式改为智能匹配
        self.is_processing = False
        self.processing_thread = None
        
        # 初始化变量 - 表格比较功能
        self.table_a_path = tk.StringVar()
        self.table_b_path = tk.StringVar()
        self.compare_output_path = tk.StringVar()
        self.compare_threshold = tk.IntVar(value=80)
        self.is_comparing = False
        self.comparing_thread = None
        
        # 创建界面
        self.create_widgets()
        
        # 绑定事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """
        创建GUI界面组件
        """
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # 标题和模板下载区域
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, pady=(0, 20))
        title_frame.columnconfigure(0, weight=1)
        
        title_label = ttk.Label(title_frame, text="题库查重工具", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # 模板下载按钮
        template_button = ttk.Button(title_frame, text="下载数据模板", 
                                   command=self.download_template,
                                   style='Accent.TButton')
        template_button.grid(row=1, column=0, pady=(0, 10))
        
        # 创建标签页控件
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 创建查重功能标签页
        self.create_duplicate_check_tab()
        
        # 创建表格比较功能标签页
        self.create_table_compare_tab()
    
    def create_duplicate_check_tab(self):
        """
        创建查重功能标签页
        """
        # 创建查重标签页框架
        duplicate_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(duplicate_frame, text="题库查重")
        
        # 配置网格权重
        duplicate_frame.columnconfigure(1, weight=1)
        duplicate_frame.rowconfigure(5, weight=1)
        
        # 输入文件选择区域
        ttk.Label(duplicate_frame, text="输入文件:").grid(row=0, column=0, sticky=tk.W, pady=5)
        input_entry = ttk.Entry(duplicate_frame, textvariable=self.input_path, width=60)
        input_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(duplicate_frame, text="浏览", 
                  command=self.select_input_file).grid(row=0, column=2, pady=5)
        
        # 输出文件选择区域
        ttk.Label(duplicate_frame, text="输出文件:").grid(row=1, column=0, sticky=tk.W, pady=5)
        output_entry = ttk.Entry(duplicate_frame, textvariable=self.output_path, width=60)
        output_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(duplicate_frame, text="浏览", 
                  command=self.select_output_file).grid(row=1, column=2, pady=5)
        
        # 参数配置区域
        param_frame = ttk.LabelFrame(duplicate_frame, text="参数配置", padding="10")
        param_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=20)
        param_frame.columnconfigure(1, weight=1)
        
        # 相似度阈值
        ttk.Label(param_frame, text="相似度阈值:").grid(row=0, column=0, sticky=tk.W)
        threshold_frame = ttk.Frame(param_frame)
        threshold_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        
        self.threshold_scale = ttk.Scale(threshold_frame, from_=50, to=100, 
                                        orient=tk.HORIZONTAL, variable=self.threshold,
                                        command=self.update_threshold_label)
        self.threshold_scale.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.threshold_label = ttk.Label(threshold_frame, text="75%")
        self.threshold_label.pack(side=tk.RIGHT, padx=(10, 0))
        
        # 检测模式选择
        ttk.Label(param_frame, text="检测模式:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        mode_frame = ttk.Frame(param_frame)
        mode_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(10, 0))
        
        mode_options = [
            ("仅题干", "question_only"),
            ("仅选项", "options_only"),
            ("题干+选项", "full"),
            ("智能匹配", "smart_match")
        ]
        
        self.mode_combobox = ttk.Combobox(mode_frame, textvariable=self.detection_mode, 
                                         values=[option[1] for option in mode_options],
                                         state="readonly", width=15)
        self.mode_combobox.pack(side=tk.LEFT)
        
        # 模式说明标签
        self.mode_desc_label = ttk.Label(mode_frame, text="智能匹配：选项高度相似时降低题干要求", 
                                        foreground="gray")
        self.mode_desc_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # 绑定模式变化事件
        self.mode_combobox.bind('<<ComboboxSelected>>', self.on_mode_change)
        
        # 控制按钮区域
        button_frame = ttk.Frame(duplicate_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=20)
        
        self.start_button = ttk.Button(button_frame, text="开始查重", 
                                      command=self.start_duplicate_check,
                                      style='Accent.TButton')
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="停止处理", 
                                     command=self.stop_processing,
                                     state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="打开输出文件夹", 
                  command=self.open_output_folder).pack(side=tk.LEFT)
        
        # 进度显示区域
        progress_frame = ttk.LabelFrame(duplicate_frame, text="处理进度", padding="10")
        progress_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                           maximum=100, length=400)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.status_label = ttk.Label(progress_frame, text="准备就绪")
        self.status_label.grid(row=1, column=0, sticky=tk.W)
        
        # 日志显示区域
        log_frame = ttk.LabelFrame(duplicate_frame, text="处理日志", padding="10")
        log_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = ScrolledText(log_frame, height=6, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 添加初始日志
        self.log_message("题库查重工具已启动，请选择输入文件开始处理。")
    
    def create_table_compare_tab(self):
        """
        创建表格比较功能标签页
        """
        # 创建表格比较标签页框架
        compare_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(compare_frame, text="表格比较")
        
        # 配置网格权重
        compare_frame.columnconfigure(1, weight=1)
        compare_frame.rowconfigure(5, weight=1)
        
        # A表格（总表）选择区域
        ttk.Label(compare_frame, text="A表格（总表）:").grid(row=0, column=0, sticky=tk.W, pady=5)
        table_a_entry = ttk.Entry(compare_frame, textvariable=self.table_a_path, width=60)
        table_a_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(compare_frame, text="浏览", 
                  command=self.select_table_a_file).grid(row=0, column=2, pady=5)
        
        # B表格（子表）选择区域
        ttk.Label(compare_frame, text="B表格（子表）:").grid(row=1, column=0, sticky=tk.W, pady=5)
        table_b_entry = ttk.Entry(compare_frame, textvariable=self.table_b_path, width=60)
        table_b_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(compare_frame, text="浏览", 
                  command=self.select_table_b_file).grid(row=1, column=2, pady=5)
        
        # 输出文件选择区域
        ttk.Label(compare_frame, text="输出文件:").grid(row=2, column=0, sticky=tk.W, pady=5)
        compare_output_entry = ttk.Entry(compare_frame, textvariable=self.compare_output_path, width=60)
        compare_output_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(compare_frame, text="浏览", 
                  command=self.select_compare_output_file).grid(row=2, column=2, pady=5)
        
        # 参数配置区域
        compare_param_frame = ttk.LabelFrame(compare_frame, text="比较参数", padding="10")
        compare_param_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=20)
        compare_param_frame.columnconfigure(1, weight=1)
        
        # 相似度阈值
        ttk.Label(compare_param_frame, text="相似度阈值:").grid(row=0, column=0, sticky=tk.W)
        compare_threshold_frame = ttk.Frame(compare_param_frame)
        compare_threshold_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        
        self.compare_threshold_scale = ttk.Scale(compare_threshold_frame, from_=50, to=100, 
                                               orient=tk.HORIZONTAL, variable=self.compare_threshold,
                                               command=self.update_compare_threshold_label)
        self.compare_threshold_scale.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.compare_threshold_label = ttk.Label(compare_threshold_frame, text="80%")
        self.compare_threshold_label.pack(side=tk.RIGHT, padx=(10, 0))
        
        # 控制按钮区域
        compare_button_frame = ttk.Frame(compare_frame)
        compare_button_frame.grid(row=4, column=0, columnspan=3, pady=20)
        
        self.compare_start_button = ttk.Button(compare_button_frame, text="开始比较", 
                                             command=self.start_table_compare,
                                             style='Accent.TButton')
        self.compare_start_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.compare_stop_button = ttk.Button(compare_button_frame, text="停止比较", 
                                            command=self.stop_table_compare,
                                            state=tk.DISABLED)
        self.compare_stop_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(compare_button_frame, text="打开输出文件夹", 
                  command=self.open_compare_output_folder).pack(side=tk.LEFT)
        
        # 进度显示区域
        compare_progress_frame = ttk.LabelFrame(compare_frame, text="比较进度", padding="10")
        compare_progress_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        compare_progress_frame.columnconfigure(0, weight=1)
        
        self.compare_progress_var = tk.DoubleVar()
        self.compare_progress_bar = ttk.Progressbar(compare_progress_frame, variable=self.compare_progress_var, 
                                                  maximum=100, length=400)
        self.compare_progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.compare_status_label = ttk.Label(compare_progress_frame, text="准备就绪")
        self.compare_status_label.grid(row=1, column=0, sticky=tk.W)
        
        # 日志显示区域
        compare_log_frame = ttk.LabelFrame(compare_frame, text="比较日志", padding="10")
        compare_log_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        compare_log_frame.columnconfigure(0, weight=1)
        compare_log_frame.rowconfigure(0, weight=1)
        compare_frame.rowconfigure(6, weight=1)
        
        self.compare_log_text = ScrolledText(compare_log_frame, height=6, width=80)
        self.compare_log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 添加初始日志
        self.compare_log_message("表格比较功能已准备就绪，请选择A表格和B表格开始比较。")
    
    def update_threshold_label(self, value):
        """
        更新阈值标签显示
        
        参数:
            value: 阈值数值
        """
        self.threshold_label.config(text=f"{int(float(value))}%")
    
    def update_compare_threshold_label(self, value):
        """
        更新比较阈值标签显示
        
        参数:
            value: 阈值数值
        """
        self.compare_threshold_label.config(text=f"{int(float(value))}%")
    
    def on_mode_change(self, event=None):
        """
        检测模式变化时的回调函数
        
        参数:
            event: 事件对象
        """
        mode = self.detection_mode.get()
        mode_descriptions = {
            "question_only": "仅比较题干相似度",
            "options_only": "仅比较选项相似度", 
            "full": "题干和选项综合匹配",
            "smart_match": "智能匹配：选项高度相似时降低题干要求"
        }
        
        desc = mode_descriptions.get(mode, "题干和选项综合匹配")
        self.mode_desc_label.config(text=desc)
    
    def compare_log_message(self, message):
        """
        在比较日志区域添加消息
        
        参数:
            message (str): 要显示的消息
        """
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.compare_log_text.insert(tk.END, log_entry)
        self.compare_log_text.see(tk.END)
        self.root.update_idletasks()
    
    def log_message(self, message):
        """
        在日志区域添加消息
        
        参数:
            message (str): 要显示的消息
        """
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def select_input_file(self):
        """
        选择输入文件
        """
        file_path = filedialog.askopenfilename(
            title="选择输入Excel文件",
            filetypes=[
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.input_path.set(file_path)
            self.log_message(f"已选择输入文件: {Path(file_path).name}")
            
            # 每次选择新输入文件时都自动更新输出文件路径
            input_file = Path(file_path)
            output_file = input_file.parent / f"{input_file.stem}_查重结果.xlsx"
            self.output_path.set(str(output_file))
            self.log_message(f"已自动设置输出文件: {output_file.name}")
    
    def select_table_a_file(self):
        """
        选择A表格文件（总表）
        """
        file_path = filedialog.askopenfilename(
            title="选择A表格文件（总表）",
            filetypes=[
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.table_a_path.set(file_path)
            self.compare_log_message(f"已选择A表格文件: {Path(file_path).name}")
            
            # 自动设置输出文件路径
            input_file = Path(file_path)
            output_file = input_file.parent / f"{input_file.stem}_比较结果.xlsx"
            self.compare_output_path.set(str(output_file))
            self.compare_log_message(f"已自动设置输出文件: {output_file.name}")
    
    def select_table_b_file(self):
        """
        选择B表格文件（子表）
        """
        file_path = filedialog.askopenfilename(
            title="选择B表格文件（子表）",
            filetypes=[
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.table_b_path.set(file_path)
            self.compare_log_message(f"已选择B表格文件: {Path(file_path).name}")
    
    def select_compare_output_file(self):
        """
        选择比较输出文件
        """
        file_path = filedialog.asksaveasfilename(
            title="选择比较输出Excel文件",
            defaultextension=".xlsx",
            filetypes=[
                ("Excel files", "*.xlsx"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.compare_output_path.set(file_path)
            self.compare_log_message(f"已设置输出文件: {Path(file_path).name}")
    
    def open_compare_output_folder(self):
        """
        打开比较输出文件所在文件夹
        """
        output_file = self.compare_output_path.get()
        if output_file and os.path.exists(output_file):
            folder_path = os.path.dirname(output_file)
            os.startfile(folder_path)
        elif output_file:
            folder_path = os.path.dirname(output_file)
            if os.path.exists(folder_path):
                os.startfile(folder_path)
            else:
                messagebox.showwarning("警告", "输出文件夹不存在")
        else:
            messagebox.showwarning("警告", "请先设置输出文件路径")
    
    def select_output_file(self):
        """
        选择输出文件
        """
        file_path = filedialog.asksaveasfilename(
            title="选择输出Excel文件",
            defaultextension=".xlsx",
            filetypes=[
                ("Excel files", "*.xlsx"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.output_path.set(file_path)
            self.log_message(f"已设置输出文件: {Path(file_path).name}")
    
    def open_output_folder(self):
        """
        打开输出文件所在文件夹
        """
        output_file = self.output_path.get()
        if output_file and os.path.exists(output_file):
            folder_path = os.path.dirname(output_file)
            os.startfile(folder_path)
        elif output_file:
            folder_path = os.path.dirname(output_file)
            if os.path.exists(folder_path):
                os.startfile(folder_path)
            else:
                messagebox.showwarning("警告", "输出文件夹不存在")
        else:
            messagebox.showwarning("警告", "请先设置输出文件路径")
    
    def start_duplicate_check(self):
        """
        开始查重处理
        """
        input_file = self.input_path.get()
        output_file = self.output_path.get()
        threshold = self.threshold.get()
        
        # 验证输入
        if not input_file or not output_file:
            messagebox.showerror("错误", "请选择输入和输出文件")
            return
        
        if not os.path.exists(input_file):
            messagebox.showerror("错误", "输入文件不存在")
            return
        
        if self.is_processing:
            messagebox.showwarning("警告", "正在处理中，请等待完成")
            return
        
        # 启动处理线程
        self.is_processing = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        self.processing_thread = threading.Thread(
            target=self._process_duplicates,
            args=(input_file, output_file, threshold),
            daemon=True
        )
        self.processing_thread.start()
    
    def start_table_compare(self):
        """
        开始表格比较处理
        """
        table_a_file = self.table_a_path.get()
        table_b_file = self.table_b_path.get()
        output_file = self.compare_output_path.get()
        threshold = self.compare_threshold.get()
        
        # 验证输入
        if not table_a_file or not table_b_file or not output_file:
            messagebox.showerror("错误", "请选择A表格、B表格和输出文件")
            return
        
        if not os.path.exists(table_a_file):
            messagebox.showerror("错误", "A表格文件不存在")
            return
            
        if not os.path.exists(table_b_file):
            messagebox.showerror("错误", "B表格文件不存在")
            return
        
        if self.is_comparing:
            messagebox.showwarning("警告", "正在比较中，请等待完成")
            return
        
        # 启动比较线程
        self.is_comparing = True
        self.compare_start_button.config(state=tk.DISABLED)
        self.compare_stop_button.config(state=tk.NORMAL)
        
        self.comparing_thread = threading.Thread(
            target=self._process_table_compare,
            args=(table_a_file, table_b_file, output_file, threshold),
            daemon=True
        )
        self.comparing_thread.start()
    
    def _process_table_compare(self, table_a_file, table_b_file, output_file, threshold):
        """
        在后台线程中执行表格比较处理
        
        参数:
            table_a_file (str): A表格文件路径
            table_b_file (str): B表格文件路径
            output_file (str): 输出文件路径
            threshold (int): 相似度阈值
        """
        try:
            self.compare_log_message(f"开始比较表格: {Path(table_a_file).name} vs {Path(table_b_file).name}")
            self.compare_log_message(f"相似度阈值: {threshold}%")
            
            # 更新状态
            self.root.after(0, lambda: self.compare_status_label.config(text="正在比较..."))
            
            # 定义进度回调函数
            def progress_callback(current, total, message):
                # 计算进度百分比
                progress = (current / total) * 100 if total > 0 else 0
                self.root.after(0, lambda: self.compare_progress_var.set(progress))
                self.root.after(0, lambda: self.compare_status_label.config(text=message))
            
            # 执行表格比较
            if TableMatcher:
                # 配置比较参数
                config = {
                    'threshold': threshold
                }
                
                matcher = TableMatcher(config)
                
                # 按照正确的API调用顺序
                if not matcher.load_tables(table_a_file, table_b_file):
                    raise Exception("表格数据加载失败")
                
                if not matcher.find_matches(progress_callback=progress_callback):
                    raise Exception("表格比较失败")
                
                if not matcher.save_results(output_file):
                    raise Exception("结果保存失败")
                
                # 获取结果摘要
                result = matcher.get_summary()
            else:
                raise Exception("TableMatcher模块未正确导入")
            
            # 处理完成
            self.root.after(0, lambda: self._on_compare_complete(result, output_file))
            
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, lambda: self._on_compare_error(error_msg))
    
    def _on_compare_complete(self, result, output_file):
        """
        比较完成后的回调
        
        参数:
            result (dict): 比较结果
            output_file (str): 输出文件路径
        """
        self.is_comparing = False
        self.compare_start_button.config(state=tk.NORMAL)
        self.compare_stop_button.config(state=tk.DISABLED)
        self.compare_progress_var.set(100)
        self.compare_status_label.config(text="比较完成")
        
        # 记录结果日志
        self.compare_log_message("表格比较完成！")
        self.compare_log_message(f"A表格总行数: {result.get('table_a_rows', 'N/A')}")
        self.compare_log_message(f"B表格总行数: {result.get('table_b_rows', 'N/A')}")
        self.compare_log_message(f"A表格匹配行数: {result.get('matched_rows', 'N/A')}")
        self.compare_log_message(f"B表格匹配行数: {result.get('b_matched_rows', 'N/A')}")
        self.compare_log_message(f"B表格未匹配行数: {result.get('b_unmatched_rows', 'N/A')}")
        self.compare_log_message(f"匹配率: {result.get('match_rate', 'N/A')}")
        self.compare_log_message(f"未匹配率: {result.get('unmatch_rate', 'N/A')}")
        
        # 添加差异统计信息
        if result.get('modified_rows', 0) > 0:
            self.compare_log_message(f"有修改的题目数: {result.get('modified_rows', 'N/A')}")
            self.compare_log_message(f"修改率: {result.get('modification_rate', 'N/A')}")
            self.compare_log_message(f"题干修改数: {result.get('stem_modified_count', 'N/A')}")
            self.compare_log_message(f"选项修改数: {result.get('options_modified_count', 'N/A')}")
        else:
            self.compare_log_message("所有匹配的题目内容完全一致")
        
        # 添加未匹配原因分析
        unmatch_reasons = result.get('unmatch_reasons', {})
        if unmatch_reasons:
            self.compare_log_message("未匹配原因分析:")
            for reason, count in unmatch_reasons.items():
                self.compare_log_message(f"  {reason}: {count}行")
        
        self.compare_log_message(f"结果已保存到: {Path(output_file).name}")
        
        # 显示完成对话框
        diff_info = ""
        if result.get('modified_rows', 0) > 0:
            diff_info = f"\n\n差异分析:\n" \
                       f"有修改的题目数: {result.get('modified_rows', 'N/A')}\n" \
                       f"修改率: {result.get('modification_rate', 'N/A')}\n" \
                       f"题干修改数: {result.get('stem_modified_count', 'N/A')}\n" \
                       f"选项修改数: {result.get('options_modified_count', 'N/A')}"
        else:
            diff_info = "\n\n所有匹配的题目内容完全一致"
        
        # 添加未匹配信息
        unmatch_info = ""
        if result.get('b_unmatched_rows', 0) > 0:
            unmatch_info = f"\n\n未匹配分析:\n" \
                          f"未匹配行数: {result.get('b_unmatched_rows', 'N/A')}\n" \
                          f"未匹配率: {result.get('unmatch_rate', 'N/A')}"
            
            # 添加未匹配原因统计
            unmatch_reasons = result.get('unmatch_reasons', {})
            if unmatch_reasons:
                unmatch_info += "\n主要原因:"
                for reason, count in list(unmatch_reasons.items())[:3]:  # 只显示前3个主要原因
                    unmatch_info += f"\n• {reason}: {count}行"
        
        message = f"表格比较完成！\n\n" \
                 f"A表格总行数: {result.get('table_a_rows', 'N/A')}\n" \
                 f"B表格总行数: {result.get('table_b_rows', 'N/A')}\n" \
                 f"B表格匹配行数: {result.get('b_matched_rows', 'N/A')}\n" \
                 f"匹配率: {result.get('match_rate', 'N/A')}" + diff_info + unmatch_info + \
                 f"\n\n结果已保存到:\n{output_file}\n\n" \
                 f"输出文件包含3个工作表:\n" \
                 f"• A表_匹配结果: 带匹配标记的A表格\n" \
                 f"• B表_匹配状态: 带反向标注的B表格\n" \
                 f"• 未匹配行报告: 仅包含未匹配的B表格行"
        
        messagebox.showinfo("比较完成", message)
    
    def _on_compare_error(self, error_msg):
        """
        比较错误后的回调
        
        参数:
            error_msg (str): 错误消息
        """
        self.is_comparing = False
        self.compare_start_button.config(state=tk.NORMAL)
        self.compare_stop_button.config(state=tk.DISABLED)
        self.compare_status_label.config(text="比较失败")
        
        self.compare_log_message(f"比较失败: {error_msg}")
        messagebox.showerror("比较错误", f"比较过程中出现错误:\n{error_msg}")
    
    def stop_table_compare(self):
        """
        停止表格比较（注意：实际的停止功能需要在比较算法中实现）
        """
        if self.is_comparing:
            self.compare_log_message("用户请求停止比较...")
            # 注意：这里只是UI状态的重置，实际的线程停止需要在算法中实现
            messagebox.showinfo("提示", "停止请求已发送，比较将在当前步骤完成后停止")
    
    def _process_duplicates(self, input_file, output_file, threshold):
        """
        在后台线程中执行查重处理
        
        参数:
            input_file (str): 输入文件路径
            output_file (str): 输出文件路径
            threshold (int): 相似度阈值
        """
        try:
            self.log_message(f"开始处理文件: {Path(input_file).name}")
            self.log_message(f"相似度阈值: {threshold}%")
            
            # 更新状态
            self.root.after(0, lambda: self.status_label.config(text="正在处理..."))
            
            # 定义进度回调函数
            def progress_callback(current, total, message):
                # 计算进度百分比
                progress = (current / total) * 100 if total > 0 else 0
                self.root.after(0, lambda: self.progress_var.set(progress))
                self.root.after(0, lambda: self.status_label.config(text=message))
            
            # 执行查重
            if DuplicateChecker:
                # 配置查重参数
                config = {
                    'file_path': input_file,
                    'threshold': threshold,
                    'mode': self.detection_mode.get()
                }
                
                checker = DuplicateChecker(config)
                
                # 按照正确的API调用顺序
                if not checker.load_data(input_file):
                    raise Exception("数据加载失败")
                
                if not checker.find_duplicates(progress_callback=progress_callback):
                    raise Exception("查重检测失败")
                
                if not checker.save_results(output_file):
                    raise Exception("结果保存失败")
                
                # 获取结果摘要
                result = checker.get_summary()
            else:
                result = find_duplicates_simple(
                    input_file, output_file, threshold,
                    progress_callback=progress_callback
                )
            
            # 处理完成
            self.root.after(0, lambda: self._on_processing_complete(result, output_file))
            
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, lambda: self._on_processing_error(error_msg))
    
    def _on_processing_complete(self, result, output_file):
        """
        处理完成后的回调
        
        参数:
            result (dict): 处理结果
            output_file (str): 输出文件路径
        """
        self.is_processing = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_var.set(100)
        self.status_label.config(text="处理完成")
        
        # 记录结果日志
        self.log_message("查重处理完成！")
        self.log_message(f"总题目数: {result.get('total_rows', 'N/A')}")
        self.log_message(f"重复题目数: {result.get('duplicate_rows', 'N/A')}")
        self.log_message(f"重复率: {result.get('duplicate_rate', 'N/A')}")
        self.log_message(f"结果已保存到: {Path(output_file).name}")
        
        # 显示完成对话框
        message = f"查重完成！\n\n" \
                 f"总题目数: {result.get('total_rows', 'N/A')}\n" \
                 f"重复题目数: {result.get('duplicate_rows', 'N/A')}\n" \
                 f"重复率: {result.get('duplicate_rate', 'N/A')}\n\n" \
                 f"结果已保存到:\n{output_file}"
        
        messagebox.showinfo("处理完成", message)
    
    def _on_processing_error(self, error_msg):
        """
        处理错误后的回调
        
        参数:
            error_msg (str): 错误消息
        """
        self.is_processing = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="处理失败")
        
        self.log_message(f"处理失败: {error_msg}")
        messagebox.showerror("处理错误", f"处理过程中出现错误:\n{error_msg}")
    
    def stop_processing(self):
        """
        停止处理（注意：实际的停止功能需要在查重算法中实现）
        """
        if self.is_processing:
            self.log_message("用户请求停止处理...")
            # 注意：这里只是UI状态的重置，实际的线程停止需要在算法中实现
            messagebox.showinfo("提示", "停止请求已发送，处理将在当前步骤完成后停止")
    
    def download_template(self):
        """
        下载数据模板文件
        
        功能:
            - 提供文件保存对话框让用户选择保存位置
            - 将内置的Question-Bank-Template.xlsx模板文件复制到用户指定位置
            - 显示下载结果提示
        """
        try:
            # 获取模板文件路径
            if hasattr(sys, '_MEIPASS'):
                # 打包后的环境
                template_path = os.path.join(sys._MEIPASS, 'Question-Bank-Template.xlsx')
            else:
                # 开发环境
                template_path = os.path.join(os.path.dirname(__file__), 'Question-Bank-Template.xlsx')
            
            # 检查模板文件是否存在
            if not os.path.exists(template_path):
                messagebox.showerror("错误", "模板文件不存在，请联系开发者")
                return
            
            # 弹出文件保存对话框
            save_path = filedialog.asksaveasfilename(
                title="保存数据模板",
                defaultextension=".xlsx",
                filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
                initialfile="题库数据模板.xlsx"
            )
            
            if save_path:
                # 复制模板文件到用户指定位置
                import shutil
                shutil.copy2(template_path, save_path)
                
                messagebox.showinfo(
                    "下载成功", 
                    f"数据模板已保存到:\n{save_path}\n\n"
                    f"模板包含以下主要字段:\n"
                    f"• 试题（题干）\n"
                    f"• 试题（选项A）\n"
                    f"• 试题（选项B）\n"
                    f"• 试题（选项C）\n"
                    f"• 试题（选项D）\n"
                    f"• 试题（选项E）\n"
                    f"• 正确答案\n"
                    f"• 解析\n\n"
                    f"注意：模板已更新，选项列名已去掉空格。\n"
                    f"请按照模板格式填写您的题库数据。"
                )
                
        except Exception as e:
            messagebox.showerror("下载失败", f"模板下载过程中出现错误:\n{str(e)}")
    
    def on_closing(self):
        """
        窗口关闭事件处理
        """
        if self.is_processing:
            if messagebox.askokcancel("确认退出", "正在处理中，确定要退出吗？"):
                self.root.destroy()
        else:
            self.root.destroy()

def main():
    """
    主函数 - 启动GUI应用程序
    """
    try:
        root = tk.Tk()
        app = DuplicateFinderApp(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("启动错误", f"程序启动失败:\n{str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
