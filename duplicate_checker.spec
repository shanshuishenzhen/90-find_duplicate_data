# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec文件 - 题库查重工具
用于配置Windows可执行文件的打包参数

使用方法:
pyinstaller duplicate_checker.spec
"""

import sys
from pathlib import Path

# 获取项目根目录
project_root = Path.cwd()

# 分析主程序文件
a = Analysis(
    ['main_gui.py'],  # 入口点文件
    pathex=[str(project_root)],  # 搜索路径
    binaries=[],  # 二进制文件
    datas=[
        ('Question-Bank-Template.xlsx', '.'),  # 包含模板文件
    ],  # 数据文件
    hiddenimports=[
        # 显式导入可能被遗漏的模块
        'pandas',
        'openpyxl',
        'rapidfuzz',
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'threading',
        'logging',
        'argparse',
        'pathlib',
        'datetime',
        'os',
        'sys',
    ],
    hookspath=[],  # 钩子路径
    hooksconfig={},  # 钩子配置
    runtime_hooks=[],  # 运行时钩子
    excludes=[],  # 排除的模块
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,  # 加密
    noarchive=False,
)

# 处理Python字节码
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# 创建可执行文件
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='题库查重工具',  # 可执行文件名称
    debug=False,  # 调试模式
    bootloader_ignore_signals=False,
    strip=False,  # 去除符号表
    upx=True,  # 使用UPX压缩
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不显示控制台窗口
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if Path('icon.ico').exists() else None,  # 应用图标
    version_file=None,  # 版本信息文件
)

# 可选：创建单文件夹分发版本（注释掉上面的EXE，启用下面的代码）
# exe = EXE(
#     pyz,
#     a.scripts,
#     [],
#     exclude_binaries=True,
#     name='题库查重工具',
#     debug=False,
#     bootloader_ignore_signals=False,
#     strip=False,
#     upx=True,
#     console=False,
#     disable_windowed_traceback=False,
#     target_arch=None,
#     codesign_identity=None,
#     entitlements_file=None,
#     icon='icon.ico' if Path('icon.ico').exists() else None,
# )
# 
# coll = COLLECT(
#     exe,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     name='题库查重工具',
# )