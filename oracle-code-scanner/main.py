#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Oracle 代码扫描器
扫描 Java 代码中引用的 Oracle 数据库对象

使用方法:
    GUI模式: python main.py
    命令行模式: python main.py -d /path/to/scan -o output.txt
"""

import sys
import os
import argparse
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rules import RuleManager
from scanner import Scanner
from exporter import Exporter


def run_gui():
    """运行GUI模式"""
    import tkinter as tk
    from gui import ScannerGUI

    root = tk.Tk()
    app = ScannerGUI(root)
    root.mainloop()


def run_cli(args):
    """运行命令行模式"""
    rule_manager = RuleManager()
    rule_manager.load_default_rules()

    # 加载自定义规则（如果存在）
    custom_rules_file = os.path.join(os.path.dirname(__file__), 'custom_rules.json')
    if os.path.exists(custom_rules_file):
        rule_manager.import_rules(custom_rules_file)

    scanner = Scanner(rule_manager)

    # 设置进度回调
    def progress_callback(current, total):
        print(f"\r扫描进度: {current}/{total}", end='', flush=True)

    scanner.set_progress_callback(progress_callback)

    print(f"开始扫描目录: {args.directory}")
    print("-" * 60)

    results = scanner.scan([args.directory])
    statistics = scanner.statistics
    summary = scanner.get_summary()

    print("\n")
    Exporter.print_summary(statistics, summary)

    # 导出结果
    if args.output:
        if args.format == 'json':
            Exporter.export_to_json(results, statistics, args.output, summary)
        elif args.format == 'csv':
            Exporter.export_to_csv(results, args.output)
        elif args.format == 'txt':
            Exporter.export_to_txt(results, statistics, args.output, summary)

        print(f"\n结果已导出到: {args.output}")

    # 保存自定义规则
    if rule_manager.custom_rules:
        rule_manager.export_rules(custom_rules_file)


def main():
    parser = argparse.ArgumentParser(
        description='Oracle 代码扫描器 - 扫描 Java 代码中的 Oracle 数据库对象引用',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  GUI模式:
    python main.py

  命令行模式:
    python main.py -d /path/to/project -o result.txt -f txt
    python main.py -d /path/to/project -o result.json -f json

预置支持的数据库对象类型:
  TABLE, VIEW, PROCEDURE, FUNCTION, PACKAGE, SEQUENCE, TRIGGER, TYPE
        """
    )

    parser.add_argument(
        '-d', '--directory',
        help='要扫描的目录路径'
    )

    parser.add_argument(
        '-o', '--output',
        help='输出文件路径'
    )

    parser.add_argument(
        '-f', '--format',
        choices=['json', 'csv', 'txt'],
        default='txt',
        help='输出格式 (默认: txt)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Oracle Code Scanner v1.0.0'
    )

    args = parser.parse_args()

    if args.directory:
        run_cli(args)
    else:
        run_gui()


if __name__ == "__main__":
    main()
