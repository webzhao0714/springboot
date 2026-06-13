"""
代码扫描器 - 遍历目录扫描代码文件
"""

import os
import re
from dataclasses import dataclass, field
from typing import List, Dict, Set, Tuple, Optional
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from rules import Rule, RuleManager, DbObjectType


@dataclass
class ScanResult:
    """扫描结果"""
    file_path: str
    line_number: int
    line_content: str
    obj_type: DbObjectType
    obj_name: str
    rule_name: str


@dataclass
class ScanStatistics:
    """扫描统计"""
    total_files: int = 0
    scanned_files: int = 0
    total_lines: int = 0
    total_matches: int = 0
    skipped_files: int = 0


class Scanner:
    """代码扫描器"""

    # 默认需要扫描的文件扩展名
    DEFAULT_EXTENSIONS = {
        '.java',      # Java源代码
        '.xml',       # XML配置 (MyBatis, Hibernate)
        '.properties', # 属性文件
        '.sql',       # SQL文件
        '.yml',       # YAML配置
        '.yaml',      # YAML配置
    }

    # 默认排除的目录
    DEFAULT_EXCLUDE_DIRS = {
        'target', 'build', '.git', '.svn', '.idea', '.vscode',
        'node_modules', 'bin', 'obj', 'dist', 'out',
        '.settings', '.classpath', '.project'
    }

    def __init__(self, rule_manager: RuleManager):
        self.rule_manager = rule_manager
        self.results: List[ScanResult] = []
        self.statistics = ScanStatistics()
        self._progress_callback = None

    def set_progress_callback(self, callback):
        """设置进度回调函数"""
        self._progress_callback = callback

    def scan(
        self,
        directories: List[str],
        extensions: Optional[Set[str]] = None,
        exclude_dirs: Optional[Set[str]] = None,
        max_workers: int = 4
    ) -> List[ScanResult]:
        """
        扫描目录

        Args:
            directories: 要扫描的目录列表
            extensions: 要扫描的文件扩展名集合
            exclude_dirs: 要排除的目录集合
            max_workers: 并行扫描的线程数

        Returns:
            扫描结果列表
        """
        self.results = []
        self.statistics = ScanStatistics()

        if extensions is None:
            extensions = self.DEFAULT_EXTENSIONS
        if exclude_dirs is None:
            exclude_dirs = self.DEFAULT_EXCLUDE_DIRS

        # 收集所有要扫描的文件
        files_to_scan = []
        for directory in directories:
            files_to_scan.extend(self._collect_files(directory, extensions, exclude_dirs))

        self.statistics.total_files = len(files_to_scan)

        # 并行扫描文件
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(self._scan_file, f): f for f in files_to_scan}
            for future in as_completed(futures):
                self.statistics.scanned_files += 1
                if self._progress_callback:
                    self._progress_callback(
                        self.statistics.scanned_files,
                        self.statistics.total_files
                    )

        return self.results

    def _collect_files(
        self,
        directory: str,
        extensions: Set[str],
        exclude_dirs: Set[str]
    ) -> List[str]:
        """收集目录下所有符合条件的文件"""
        files = []
        directory = os.path.abspath(directory)

        for root, dirs, filenames in os.walk(directory):
            # 排除目录
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for filename in filenames:
                ext = os.path.splitext(filename)[1].lower()
                if ext in extensions:
                    files.append(os.path.join(root, filename))

        return files

    def _scan_file(self, filepath: str) -> List[ScanResult]:
        """扫描单个文件"""
        results = []
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()

            self.statistics.total_lines += len(lines)

            # 编译所有启用的规则
            enabled_rules = self.rule_manager.get_enabled_rules()
            compiled_patterns = []
            for rule in enabled_rules:
                try:
                    compiled_patterns.append((rule, re.compile(rule.pattern)))
                except re.error as e:
                    print(f"规则 {rule.name} 正则表达式错误: {e}")

            # 逐行扫描
            for line_no, line in enumerate(lines, 1):
                for rule, pattern in compiled_patterns:
                    if pattern.search(line):
                        # 提取匹配的对象名
                        match = pattern.search(line)
                        if match:
                            groups = match.groups()
                            if groups:
                                obj_name = groups[0] if isinstance(groups[0], str) else str(groups[0])
                            else:
                                obj_name = match.group(0)

                            # 清理对象名（去除引号等）
                            obj_name = self._clean_object_name(obj_name)

                            result = ScanResult(
                                file_path=filepath,
                                line_number=line_no,
                                line_content=line.strip(),
                                obj_type=rule.obj_type,
                                obj_name=obj_name,
                                rule_name=rule.name
                            )
                            results.append(result)
                            self.results.append(result)
                            self.statistics.total_matches += 1

        except Exception as e:
            print(f"扫描文件 {filepath} 时出错: {e}")

        return results

    def _clean_object_name(self, name: str) -> str:
        """清理对象名称"""
        if not name:
            return ""
        # 去除首尾空白
        name = name.strip()
        # 去除可能的引号
        name = name.strip('"').strip("'")
        # 去除 schema.table 格式中的 schema 前缀（如果需要）
        # 这里保留完整名称，让用户决定是否需要
        return name

    def get_results_by_type(self, obj_type: DbObjectType) -> List[ScanResult]:
        """按类型获取结果"""
        return [r for r in self.results if r.obj_type == obj_type]

    def get_summary(self) -> Dict[DbObjectType, Set[str]]:
        """获取汇总结果（去重）"""
        summary = {typ: set() for typ in DbObjectType}

        for result in self.results:
            # 提取不带schema前缀的名称（如果有）
            obj_name = result.obj_name
            if '.' in obj_name:
                # 如果有schema前缀，也添加不带前缀的
                schema, name = obj_name.split('.', 1)
                summary[result.obj_type].add(name.strip())
            summary[result.obj_type].add(obj_name.strip())

        return summary
