#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
题库查重工具 - 自动化打包脚本

功能说明:
- 自动检查和安装依赖
- 清理旧的构建文件
- 执行PyInstaller打包
- 验证打包结果
- 生成发布包

使用方法:
python build.py [--clean] [--no-upx] [--debug]

参数说明:
--clean: 清理所有构建文件后退出
--no-upx: 禁用UPX压缩
--debug: 启用调试模式
"""

import os
import sys
import shutil
import subprocess
import argparse
from pathlib import Path
import time


class BuildTool:
    """打包工具类"""
    
    def __init__(self):
        """初始化打包工具"""
        self.project_root = Path.cwd()
        self.dist_dir = self.project_root / 'dist'
        self.build_dir = self.project_root / 'build'
        self.spec_file = self.project_root / 'duplicate_checker.spec'
        
    def log(self, message: str, level: str = 'INFO'):
        """输出日志信息
        
        Args:
            message: 日志消息
            level: 日志级别 (INFO, WARNING, ERROR)
        """
        timestamp = time.strftime('%H:%M:%S')
        print(f"[{timestamp}] {level}: {message}")
    
    def check_dependencies(self):
        """检查和安装依赖包
        
        Returns:
            bool: 依赖检查是否成功
        """
        self.log("检查项目依赖...")
        
        requirements_file = self.project_root / 'requirements.txt'
        if not requirements_file.exists():
            self.log("未找到requirements.txt文件", 'ERROR')
            return False
        
        try:
            # 安装依赖
            self.log("安装项目依赖...")
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
                capture_output=True,
                text=True,
                cwd=self.project_root
            )
            
            if result.returncode != 0:
                self.log(f"依赖安装失败: {result.stderr}", 'ERROR')
                return False
            
            self.log("依赖安装完成")
            return True
            
        except Exception as e:
            self.log(f"依赖检查失败: {e}", 'ERROR')
            return False
    
    def clean_build_files(self):
        """清理构建文件"""
        self.log("清理构建文件...")
        
        # 清理目录列表
        clean_dirs = [self.dist_dir, self.build_dir]
        clean_files = [self.project_root / '题库查重工具.spec']
        
        # 删除目录
        for dir_path in clean_dirs:
            if dir_path.exists():
                try:
                    shutil.rmtree(dir_path)
                    self.log(f"已删除目录: {dir_path}")
                except Exception as e:
                    self.log(f"删除目录失败 {dir_path}: {e}", 'WARNING')
        
        # 删除文件
        for file_path in clean_files:
            if file_path.exists():
                try:
                    file_path.unlink()
                    self.log(f"已删除文件: {file_path}")
                except Exception as e:
                    self.log(f"删除文件失败 {file_path}: {e}", 'WARNING')
        
        self.log("构建文件清理完成")
    
    def build_executable(self, use_upx: bool = True, debug: bool = False):
        """构建可执行文件
        
        Args:
            use_upx: 是否使用UPX压缩
            debug: 是否启用调试模式
            
        Returns:
            bool: 构建是否成功
        """
        self.log("开始构建可执行文件...")
        
        if not self.spec_file.exists():
            self.log(f"未找到spec文件: {self.spec_file}", 'ERROR')
            return False
        
        # 修改spec文件中的UPX和调试设置
        if not use_upx or debug:
            self.log("修改spec文件配置...")
            self._modify_spec_file(use_upx, debug)
        
        try:
            # 执行PyInstaller
            cmd = [sys.executable, '-m', 'PyInstaller', str(self.spec_file)]
            
            self.log(f"执行命令: {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.log(f"构建失败: {result.stderr}", 'ERROR')
                return False
            
            self.log("可执行文件构建完成")
            return True
            
        except Exception as e:
            self.log(f"构建过程出错: {e}", 'ERROR')
            return False
    
    def _modify_spec_file(self, use_upx: bool, debug: bool):
        """修改spec文件配置
        
        Args:
            use_upx: 是否使用UPX压缩
            debug: 是否启用调试模式
        """
        try:
            with open(self.spec_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 修改UPX设置
            if not use_upx:
                content = content.replace('upx=True', 'upx=False')
            
            # 修改调试设置
            if debug:
                content = content.replace('debug=False', 'debug=True')
                content = content.replace('console=False', 'console=True')
            
            with open(self.spec_file, 'w', encoding='utf-8') as f:
                f.write(content)
                
        except Exception as e:
            self.log(f"修改spec文件失败: {e}", 'WARNING')
    
    def verify_build(self):
        """验证构建结果
        
        Returns:
            bool: 验证是否成功
        """
        self.log("验证构建结果...")
        
        exe_file = self.dist_dir / '题库查重工具.exe'
        if not exe_file.exists():
            self.log(f"未找到可执行文件: {exe_file}", 'ERROR')
            return False
        
        # 检查文件大小
        file_size = exe_file.stat().st_size / (1024 * 1024)  # MB
        self.log(f"可执行文件大小: {file_size:.2f} MB")
        
        if file_size < 1:
            self.log("可执行文件大小异常，可能构建失败", 'WARNING')
            return False
        
        self.log("构建结果验证通过")
        return True
    
    def create_release_package(self):
        """创建发布包
        
        Returns:
            bool: 创建是否成功
        """
        self.log("创建发布包...")
        
        try:
            # 创建发布目录
            release_dir = self.project_root / 'release'
            if release_dir.exists():
                shutil.rmtree(release_dir)
            release_dir.mkdir()
            
            # 复制可执行文件
            exe_file = self.dist_dir / '题库查重工具.exe'
            if exe_file.exists():
                shutil.copy2(exe_file, release_dir)
                self.log(f"已复制可执行文件到: {release_dir}")
            
            # 复制说明文件
            readme_file = self.project_root / 'README.md'
            if readme_file.exists():
                shutil.copy2(readme_file, release_dir)
                self.log("已复制README.md")
            
            # 创建使用说明
            usage_file = release_dir / '使用说明.txt'
            with open(usage_file, 'w', encoding='utf-8') as f:
                f.write("题库查重工具 使用说明\n")
                f.write("=" * 30 + "\n\n")
                f.write("1. 双击 '题库查重工具.exe' 启动程序\n")
                f.write("2. 点击 '选择输入文件' 选择要查重的Excel文件\n")
                f.write("3. 设置查重参数（可选）\n")
                f.write("4. 点击 '开始查重' 执行查重操作\n")
                f.write("5. 查重完成后会自动保存结果文件\n\n")
                f.write("注意事项:\n")
                f.write("- 支持的文件格式: .xlsx, .xls\n")
                f.write("- 确保Excel文件包含题干和选项列\n")
                f.write("- 大文件处理可能需要较长时间\n")
            
            self.log(f"发布包创建完成: {release_dir}")
            return True
            
        except Exception as e:
            self.log(f"创建发布包失败: {e}", 'ERROR')
            return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='题库查重工具打包脚本')
    parser.add_argument('--clean', action='store_true', help='清理构建文件后退出')
    parser.add_argument('--no-upx', action='store_true', help='禁用UPX压缩')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    
    args = parser.parse_args()
    
    # 创建构建工具实例
    builder = BuildTool()
    
    try:
        # 清理构建文件
        builder.clean_build_files()
        
        if args.clean:
            builder.log("清理完成，退出")
            return 0
        
        # 检查依赖
        if not builder.check_dependencies():
            return 1
        
        # 构建可执行文件
        if not builder.build_executable(use_upx=not args.no_upx, debug=args.debug):
            return 1
        
        # 验证构建结果
        if not builder.verify_build():
            return 1
        
        # 创建发布包
        if not builder.create_release_package():
            return 1
        
        builder.log("打包完成！")
        builder.log("可执行文件位置: dist/题库查重工具.exe")
        builder.log("发布包位置: release/")
        
        return 0
        
    except KeyboardInterrupt:
        builder.log("用户中断操作", 'WARNING')
        return 1
    except Exception as e:
        builder.log(f"打包过程出错: {e}", 'ERROR')
        return 1


if __name__ == '__main__':
    sys.exit(main())