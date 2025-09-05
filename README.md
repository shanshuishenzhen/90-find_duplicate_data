# 题库查重工具

一个基于Python的Excel题库数据查重工具，支持GUI界面操作和命令行批处理，使用模糊匹配算法检测重复试题。

## 功能特性

- **智能查重算法**：基于rapidfuzz库的模糊匹配，支持题干和选项的相似度检测
- **GUI界面**：基于tkinter的用户友好界面，支持文件拖拽和进度显示
- **批量处理**：支持命令行模式，适合大批量数据处理
- **Excel兼容**：完全兼容Excel格式，支持.xlsx和.xls文件
- **自动依赖管理**：内置依赖检测和自动安装功能
- **详细报告**：生成包含重复标记和相似度评分的详细报告

## 项目结构

```
d:\90-find_duplicate_data\
├── .venv/                      # Python虚拟环境
├── uploads/                    # 上传文件目录
│   ├── find_duplicate_data.xlsx
│   ├── Paper-Compilation-Template_SPCT-4-LL.xlsx
│   └── Question-Bank-Template_SPCT-4-LL.xlsx
├── find_duplicate.py           # 核心查重算法模块
├── main_gui.py                 # GUI界面主程序
├── read_header.py              # Excel表头读取工具
├── setup_env.py                # 环境配置脚本
├── requirements.txt            # 项目依赖列表
├── pyproject.toml              # 项目配置文件
├── .gitignore                  # Git忽略文件配置
└── README.md                   # 项目说明文档
```

## 环境要求

- **Python版本**：3.8 或更高版本
- **操作系统**：Windows 10/11（主要测试平台）
- **内存要求**：建议4GB以上（处理大型Excel文件时）

## 快速开始

### 方法一：使用预编译可执行文件（最简单）

1. **下载可执行文件**
   - 从发布页面下载 `题库查重工具.exe`
   - 或使用本地打包的可执行文件

2. **直接运行**
   - 双击 `题库查重工具.exe` 启动程序
   - 无需安装Python环境或依赖包
   - 支持所有Windows 10/11系统

3. **使用说明**
   - 程序启动后会显示GUI界面
   - 按照界面提示选择Excel文件进行查重
   - 结果文件会自动保存到同目录

### 方法二：自动环境配置（开发者推荐）

1. **克隆或下载项目**
   ```bash
   cd d:\90-find_duplicate_data
   ```

2. **运行环境配置脚本**
   ```bash
   python setup_env.py
   ```
   
   脚本将自动：
   - 检测Python版本兼容性
   - 创建虚拟环境
   - 安装所有依赖包
   - 验证环境配置

3. **启动GUI程序**
   ```bash
   python main_gui.py
   ```

### 方法二：手动环境配置

1. **创建虚拟环境**
   ```bash
   python -m venv .venv
   ```

2. **激活虚拟环境**
   ```bash
   # Windows
   .venv\Scripts\activate
   
   # Linux/Mac
   source .venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **验证安装**
   ```bash
   python setup_env.py --check
   ```

## 使用说明

### GUI界面使用

1. **启动程序**
   ```bash
   python main_gui.py
   ```

2. **选择文件**
   - 点击"选择文件"按钮
   - 或直接拖拽Excel文件到界面

3. **配置参数**
   - 设置相似度阈值（默认85%）
   - 选择检测模式（题干+选项/仅题干）

4. **开始查重**
   - 点击"开始查重"按钮
   - 查看进度条和状态信息

5. **查看结果**
   - 结果文件自动保存为 `*_with_repeat.xlsx`
   - 包含重复标记和相似度评分

### 命令行使用

```bash
# 基本用法
python find_duplicate.py

# 指定输入文件
python find_duplicate.py --input uploads/your_file.xlsx

# 设置相似度阈值
python find_duplicate.py --threshold 90

# 仅检测题干相似度
python find_duplicate.py --mode question_only
```

### 表头读取工具

```bash
# 查看Excel文件表头结构
python read_header.py
```

## 核心依赖

| 包名 | 版本要求 | 用途 |
|------|----------|------|
| pandas | >=1.3.0 | Excel文件读写和数据处理 |
| rapidfuzz | >=2.0.0 | 高性能模糊字符串匹配 |
| openpyxl | >=3.0.0 | Excel文件格式支持 |
| tkinter | 内置 | GUI界面框架 |

## 配置选项

### 查重参数配置

- **相似度阈值**：默认85%，可调整范围60%-95%
- **检测模式**：
  - `full`：题干+选项全面检测（默认）
  - `question_only`：仅检测题干相似度
  - `options_only`：仅检测选项相似度

### 性能优化配置

- **批处理大小**：默认1000行，可根据内存调整
- **并行处理**：支持多线程处理大文件
- **内存管理**：自动垃圾回收和内存优化

## 故障排除

### 常见问题

1. **依赖安装失败**
   ```bash
   # 升级pip
   python -m pip install --upgrade pip
   
   # 强制重新安装
   python setup_env.py --force
   ```

2. **Excel文件读取错误**
   - 确保文件未被其他程序占用
   - 检查文件格式是否为.xlsx或.xls
   - 验证文件是否损坏

3. **内存不足错误**
   - 减少批处理大小
   - 关闭其他占用内存的程序
   - 考虑分批处理大文件

4. **GUI界面无响应**
   - 检查是否有后台进程运行
   - 重启程序
   - 检查系统资源使用情况

### 环境检查

```bash
# 检查Python版本
python --version

# 检查依赖安装状态
python setup_env.py --check

# 验证核心功能
python -c "import pandas, rapidfuzz, openpyxl; print('所有依赖正常')"
```

## 打包说明

### 生成Windows可执行文件

本项目支持将Python代码打包为独立的Windows可执行文件，无需用户安装Python环境。

#### 打包环境要求

- **Python版本**：3.8 或更高版本
- **操作系统**：Windows 10/11
- **依赖工具**：PyInstaller 5.0+

#### 自动打包（推荐）

1. **安装打包依赖**
   ```bash
   pip install pyinstaller>=5.0.0
   ```

2. **运行打包脚本**
   ```bash
   python build.py
   ```
   
   脚本将自动：
   - 清理旧的构建文件
   - 检查并安装项目依赖
   - 使用PyInstaller进行打包
   - 验证生成的exe文件
   - 创建发布包

3. **查看结果**
   - 可执行文件：`dist/题库查重工具.exe`
   - 构建日志：`build/` 目录
   - 发布包：`release/` 目录（如果生成）

#### 手动打包

1. **生成应用图标**
   ```bash
   python create_icon.py
   ```

2. **执行PyInstaller打包**
   ```bash
   python -m PyInstaller duplicate_checker.spec
   ```

3. **测试可执行文件**
   ```bash
   "dist/题库查重工具.exe"
   ```

#### 打包配置文件

- **`duplicate_checker.spec`**：PyInstaller配置文件
  - 配置入口点为 `main_gui.py`
  - 包含所有必要的依赖模块
  - 设置应用图标和窗口模式
  - 优化文件大小和启动速度

- **`build.py`**：自动化打包脚本
  - 支持命令行参数配置
  - 集成依赖检查和安装
  - 自动清理和验证功能
  - 生成发布包和文档

#### 打包选项说明

```bash
# 基本打包
python build.py

# 清理模式（删除旧文件）
python build.py --clean

# 调试模式（保留控制台）
python build.py --debug

# 禁用UPX压缩
python build.py --no-upx

# 生成发布包
python build.py --release
```

#### 文件结构说明

打包完成后的目录结构：
```
d:\90-find_duplicate_data\
├── dist/                       # 打包输出目录
│   └── 题库查重工具.exe         # 可执行文件
├── build/                      # 构建临时文件
│   └── duplicate_checker/      # PyInstaller构建缓存
├── duplicate_checker.spec      # PyInstaller配置
├── build.py                    # 自动打包脚本
├── create_icon.py              # 图标生成脚本
├── icon.ico                    # 应用图标文件
└── icon.svg                    # 原始SVG图标
```

#### 故障排除

1. **打包失败**
   ```bash
   # 清理并重新打包
   python build.py --clean
   
   # 检查依赖安装
   pip install -r requirements.txt
   ```

2. **exe文件无法运行**
   - 检查Windows Defender或杀毒软件
   - 确保系统支持64位应用程序
   - 查看是否缺少Visual C++运行库

3. **文件过大**
   ```bash
   # 启用UPX压缩
   python build.py --upx
   
   # 排除不必要的模块
   # 编辑 duplicate_checker.spec 文件
   ```

4. **启动缓慢**
   - 第一次运行会较慢（解压缓存）
   - 后续运行速度会显著提升
   - 可考虑使用 `--onedir` 模式

## 开发说明

### 代码结构

- `find_duplicate.py`：核心算法实现
- `main_gui.py`：GUI界面和用户交互
- `read_header.py`：数据预处理工具
- `setup_env.py`：环境管理和依赖安装

### 扩展开发

1. **添加新的相似度算法**
   - 在`find_duplicate.py`中扩展算法函数
   - 更新配置选项

2. **优化GUI界面**
   - 修改`main_gui.py`中的界面布局
   - 添加新的用户交互功能

3. **支持新的文件格式**
   - 扩展文件读取函数
   - 更新依赖配置

## 版本历史

- **v1.0.0**：初始版本，基本查重功能
- **v1.1.0**：添加GUI界面支持
- **v1.2.0**：优化算法性能，添加批处理
- **v1.3.0**：完善环境管理和依赖配置

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 项目仓库：[GitHub链接]
- 邮箱：[联系邮箱]
- 文档：[在线文档链接]

## 致谢

感谢以下开源项目的支持：
- [pandas](https://pandas.pydata.org/) - 数据处理框架
- [rapidfuzz](https://github.com/maxbachmann/RapidFuzz) - 高性能字符串匹配
- [openpyxl](https://openpyxl.readthedocs.io/) - Excel文件处理