"""
导出器 - 将扫描结果导出为各种格式
"""

import json
import csv
from typing import List, Dict
from datetime import datetime
from pathlib import Path

from scanner import ScanResult, ScanStatistics
from rules import DbObjectType


class Exporter:
    """结果导出器"""

    @staticmethod
    def export_to_json(
        results: List[ScanResult],
        statistics: ScanStatistics,
        filepath: str,
        summary: Dict[DbObjectType, set]
    ):
        """导出为JSON格式"""
        output = {
            "scanTime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "statistics": {
                "totalFiles": statistics.total_files,
                "scannedFiles": statistics.scanned_files,
                "totalLines": statistics.total_lines,
                "totalMatches": statistics.total_matches,
                "skippedFiles": statistics.skipped_files
            },
            "summary": {
                typ.value: sorted(list(names))
                for typ, names in summary.items()
                if names
            },
            "details": [
                {
                    "file": r.file_path,
                    "line": r.line_number,
                    "content": r.line_content,
                    "type": r.obj_type.value,
                    "name": r.obj_name,
                    "rule": r.rule_name
                }
                for r in results
            ]
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

    @staticmethod
    def export_to_csv(
        results: List[ScanResult],
        filepath: str
    ):
        """导出为CSV格式"""
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            # 写入表头
            writer.writerow(['文件路径', '行号', '对象类型', '对象名称', '匹配规则', '代码内容'])
            # 写入数据
            for r in results:
                writer.writerow([
                    r.file_path,
                    r.line_number,
                    r.obj_type.value,
                    r.obj_name,
                    r.rule_name,
                    r.line_content
                ])

    @staticmethod
    def export_to_txt(
        results: List[ScanResult],
        statistics: ScanStatistics,
        filepath: str,
        summary: Dict[DbObjectType, set]
    ):
        """导出为文本格式（可读性最好）"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("Oracle 代码扫描报告\n")
            f.write("=" * 80 + "\n")
            f.write(f"扫描时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"扫描文件: {statistics.scanned_files}/{statistics.total_files}\n")
            f.write(f"总行数: {statistics.total_lines}\n")
            f.write(f"匹配次数: {statistics.total_matches}\n")
            f.write("\n")

            # 按类型汇总
            f.write("-" * 80 + "\n")
            f.write("【汇总结果 - 按类型分组】\n")
            f.write("-" * 80 + "\n")

            for typ in DbObjectType:
                names = summary.get(typ, set())
                if names:
                    f.write(f"\n{typ.value} ({len(names)}):\n")
                    for name in sorted(names):
                        f.write(f"  - {name}\n")

            # 详细结果
            f.write("\n")
            f.write("-" * 80 + "\n")
            f.write("【详细结果】\n")
            f.write("-" * 80 + "\n")

            # 按文件分组显示
            current_file = None
            for r in sorted(results, key=lambda x: (x.file_path, x.line_number)):
                if r.file_path != current_file:
                    current_file = r.file_path
                    f.write(f"\n>>> {current_file}\n")

                f.write(f"  [{r.line_number}] {r.obj_type.value}: {r.obj_name}\n")
                f.write(f"      {r.line_content[:100]}{'...' if len(r.line_content) > 100 else ''}\n")

    @staticmethod
    def export_to_sql(
        summary: Dict[DbObjectType, set],
        filepath: str
    ):
        """导出为建表SQL（便于查看表结构）"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("-- Oracle 代码扫描结果 - 对象清单\n")
            f.write(f"-- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            for typ in DbObjectType:
                names = summary.get(typ, set())
                if names:
                    f.write(f"-- {typ.value} ({len(names)}个)\n")
                    for name in sorted(names):
                        f.write(f"-- {name}\n")
                    f.write("\n")

    @staticmethod
    def print_summary(
        statistics: ScanStatistics,
        summary: Dict[DbObjectType, set]
    ):
        """打印汇总信息到控制台"""
        print("\n" + "=" * 60)
        print("扫描完成!")
        print("=" * 60)
        print(f"扫描文件数: {statistics.scanned_files}/{statistics.total_files}")
        print(f"总行数: {statistics.total_lines}")
        print(f"总匹配数: {statistics.total_matches}")
        print()

        print("-" * 60)
        print("【汇总结果】")
        print("-" * 60)

        for typ in DbObjectType:
            names = summary.get(typ, set())
            if names:
                print(f"\n{typ.value} ({len(names)}):")
                for name in sorted(names):
                    print(f"  - {name}")

        print()
