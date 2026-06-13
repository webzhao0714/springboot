"""
GUI界面 - 基于tkinter的图形界面
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import List, Dict, Set
import threading

from rules import Rule, RuleManager, DbObjectType
from scanner import Scanner, ScanResult, ScanStatistics
from exporter import Exporter


class ScannerGUI:
    """扫描器图形界面"""

    def __init__(self, root):
        self.root = root
        self.root.title("Oracle代码扫描器 v1.0.0")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)

        # 初始化组件
        self.rule_manager = RuleManager()
        self.rule_manager.load_default_rules()
        self.scanner = Scanner(self.rule_manager)

        # 扫描结果
        self.scan_results: List[ScanResult] = []
        self.scan_statistics = ScanStatistics()
        self.summary: Dict[DbObjectType, Set[str]] = {}

        # 扫描目录
        self.scan_directories: List[str] = []

        # 创建界面
        self._create_menu()
        self._create_main_frame()

    def _create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="添加扫描目录", command=self._add_directory)
        file_menu.add_command(label="导入规则", command=self._import_rules)
        file_menu.add_command(label="导出规则", command=self._export_rules)
        file_menu.add_separator()
        file_menu.add_command(label="导出结果(JSON)", command=lambda: self._export_results("json"))
        file_menu.add_command(label="导出结果(CSV)", command=lambda: self._export_results("csv"))
        file_menu.add_command(label="导出结果(TXT)", command=lambda: self._export_results("txt"))
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="使用说明", command=self._show_help)

    def _create_main_frame(self):
        """创建主框架"""
        # 顶部 - 目录选择区域
        top_frame = ttk.LabelFrame(self.root, text="扫描目录", padding=10)
        top_frame.pack(fill=tk.BOTH, padx=10, pady=5)

        self.dir_listbox = tk.Listbox(top_frame, height=3, width=80)
        self.dir_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        dir_scroll = ttk.Scrollbar(top_frame, orient=tk.VERTICAL, command=self.dir_listbox.yview)
        dir_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.dir_listbox.config(yscrollcommand=dir_scroll.set)

        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="添加", command=self._add_directory).pack(fill=tk.X)
        ttk.Button(btn_frame, text="移除", command=self._remove_directory).pack(fill=tk.X)
        ttk.Button(btn_frame, text="清空", command=self._clear_directories).pack(fill=tk.X)

        # 中部 - 规则配置和结果显示
        middle_frame = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        middle_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 左侧 - 规则配置
        left_frame = ttk.LabelFrame(middle_frame, text="扫描规则", padding=5)
        middle_frame.add(left_frame, weight=1)

        # 规则列表
        rule_frame = ttk.Frame(left_frame)
        rule_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('名称', '类型', '启用', '优先级')
        self.rule_tree = ttk.Treeview(rule_frame, columns=columns, show='headings', height=12)

        for col in columns:
            self.rule_tree.heading(col, text=col)
            self.rule_tree.column(col, width=80 if col != '名称' else 150)

        rule_scroll = ttk.Scrollbar(rule_frame, orient=tk.VERTICAL, command=self.rule_tree.yview)
        self.rule_tree.config(yscrollcommand=rule_scroll.set)

        self.rule_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        rule_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._populate_rules()

        # 规则按钮
        rule_btn_frame = ttk.Frame(left_frame)
        rule_btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(rule_btn_frame, text="全选", command=self._enable_all_rules).pack(side=tk.LEFT, padx=2)
        ttk.Button(rule_btn_frame, text="全取消", command=self._disable_all_rules).pack(side=tk.LEFT, padx=2)
        ttk.Button(rule_btn_frame, text="添加自定义规则", command=self._add_custom_rule).pack(side=tk.LEFT, padx=2)

        # 右侧 - 结果显示
        right_frame = ttk.LabelFrame(middle_frame, text="扫描结果", padding=5)
        middle_frame.add(right_frame, weight=2)

        # 结果统计
        stats_frame = ttk.Frame(right_frame)
        stats_frame.pack(fill=tk.X)
        self.stats_label = ttk.Label(stats_frame, text="未扫描")
        self.stats_label.pack(side=tk.LEFT)

        # 结果列表
        result_frame = ttk.Frame(right_frame)
        result_frame.pack(fill=tk.BOTH, expand=True)

        result_columns = ('类型', '对象名称', '文件', '行号')
        self.result_tree = ttk.Treeview(result_frame, columns=result_columns, show='tree headings', height=15)

        # 设置列
        self.result_tree.heading('#0', text='')
        self.result_tree.heading('类型', text='类型')
        self.result_tree.heading('对象名称', text='对象名称')
        self.result_tree.heading('文件', text='文件')
        self.result_tree.heading('行号', text='行号')

        self.result_tree.column('#0', width=30)
        self.result_tree.column('类型', width=80)
        self.result_tree.column('对象名称', width=150)
        self.result_tree.column('文件', width=300)
        self.result_tree.column('行号', width=60)

        result_scroll_y = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        result_scroll_x = ttk.Scrollbar(result_frame, orient=tk.HORIZONTAL, command=self.result_tree.xview)
        self.result_tree.config(yscrollcommand=result_scroll_y.set, xscrollcommand=result_scroll_x.set)

        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        result_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        result_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        # 双击查看详情
        self.result_tree.bind('<Double-1>', self._show_result_detail)

        # 底部 - 扫描按钮和进度
        bottom_frame = ttk.Frame(self.root, padding=10)
        bottom_frame.pack(fill=tk.X)

        self.scan_btn = ttk.Button(bottom_frame, text="开始扫描", command=self._start_scan)
        self.scan_btn.pack(side=tk.LEFT, padx=5)

        self.progress_var = tk.StringVar(value="")
        self.progress_label = ttk.Label(bottom_frame, textvariable=self.progress_var)
        self.progress_label.pack(side=tk.LEFT, padx=10)

        # 汇总显示
        summary_frame = ttk.LabelFrame(self.root, text="汇总结果", padding=5)
        summary_frame.pack(fill=tk.X, padx=10, pady=5)

        self.summary_text = scrolledtext.ScrolledText(summary_frame, height=6, state='disabled')
        self.summary_text.pack(fill=tk.X)

    def _populate_rules(self):
        """填充规则列表"""
        self.rule_tree.delete(*self.rule_tree.get_children())
        for rule in self.rule_manager.rules + self.rule_manager.custom_rules:
            self.rule_tree.insert('', tk.END, values=(
                rule.name,
                rule.obj_type.value,
                "✓" if rule.enabled else "✗",
                rule.priority
            ), tags=(rule.name,))

    def _add_directory(self):
        """添加扫描目录"""
        dir_path = filedialog.askdirectory(title="选择要扫描的目录")
        if dir_path and dir_path not in self.scan_directories:
            self.scan_directories.append(dir_path)
            self.dir_listbox.insert(tk.END, dir_path)

    def _remove_directory(self):
        """移除选中的目录"""
        selection = self.dir_listbox.curselection()
        if selection:
            idx = selection[0]
            self.dir_listbox.delete(idx)
            self.scan_directories.pop(idx)

    def _clear_directories(self):
        """清空目录列表"""
        self.dir_listbox.delete(0, tk.END)
        self.scan_directories.clear()

    def _import_rules(self):
        """导入规则"""
        filepath = filedialog.askopenfilename(
            title="选择规则文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        if filepath:
            self.rule_manager.import_rules(filepath)
            self._populate_rules()
            messagebox.showinfo("成功", "规则导入成功！")

    def _export_rules(self):
        """导出规则"""
        filepath = filedialog.asksaveasfilename(
            title="保存规则文件",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json")]
        )
        if filepath:
            self.rule_manager.export_rules(filepath)
            messagebox.showinfo("成功", "规则导出成功！")

    def _export_results(self, format_type: str):
        """导出结果"""
        if not self.scan_results:
            messagebox.showwarning("警告", "没有可导出的结果！")
            return

        filetypes = {
            "json": ("JSON文件", "*.json"),
            "csv": ("CSV文件", "*.csv"),
            "txt": ("文本文件", "*.txt")
        }

        filepath = filedialog.asksaveasfilename(
            title=f"导出{format_type.upper()}结果",
            defaultextension=f".{format_type}",
            filetypes=[filetypes[format_type], ("所有文件", "*.*")]
        )

        if filepath:
            if format_type == "json":
                Exporter.export_to_json(self.scan_results, self.scan_statistics, filepath, self.summary)
            elif format_type == "csv":
                Exporter.export_to_csv(self.scan_results, filepath)
            elif format_type == "txt":
                Exporter.export_to_txt(self.scan_results, self.scan_statistics, filepath, self.summary)
            messagebox.showinfo("成功", f"结果已导出到:\n{filepath}")

    def _show_help(self):
        """显示帮助"""
        help_text = """
Oracle 代码扫描器使用说明

【功能说明】
扫描 Java 代码中引用的 Oracle 数据库对象，包括：
- 表 (TABLE)
- 视图 (VIEW)
- 存储过程 (PROCEDURE)
- 函数 (FUNCTION)
- 包 (PACKAGE)
- 序列 (SEQUENCE)
- 触发器 (TRIGGER)
- 类型 (TYPE)

【使用方法】
1. 点击"添加"按钮添加要扫描的代码目录
2. 在左侧规则列表中勾选要启用的规则
3. 点击"开始扫描"按钮
4. 查看结果，可双击查看详情
5. 导出结果到文件

【自定义规则】
支持添加自定义正则表达式规则来匹配特殊的代码模式。

【导出格式】
- JSON: 包含完整信息，便于程序处理
- CSV: 可用 Excel 打开
- TXT: 人类可读的文本报告
        """
        messagebox.showinfo("使用说明", help_text)

    def _start_scan(self):
        """开始扫描"""
        if not self.scan_directories:
            messagebox.showwarning("警告", "请先添加要扫描的目录！")
            return

        # 检查是否有启用的规则
        enabled_rules = self.rule_manager.get_enabled_rules()
        if not enabled_rules:
            messagebox.showwarning("警告", "请至少启用一个扫描规则！")
            return

        # 在新线程中执行扫描
        self.scan_btn.config(state='disabled')
        self.progress_var.set("准备扫描...")

        thread = threading.Thread(target=self._do_scan)
        thread.daemon = True
        thread.start()

    def _do_scan(self):
        """执行扫描（在线程中运行）"""
        try:
            def progress_callback(current, total):
                self.root.after(0, lambda: self.progress_var.set(f"扫描中: {current}/{total}"))

            self.scanner.set_progress_callback(progress_callback)

            self.scan_results = self.scanner.scan(self.scan_directories)
            self.scan_statistics = self.scanner.statistics
            self.summary = self.scanner.get_summary()

            # 在主线程更新界面
            self.root.after(0, self._update_results)
            self.root.after(0, lambda: self.progress_var.set("扫描完成！"))
            self.root.after(0, lambda: self.scan_btn.config(state='normal'))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("错误", f"扫描出错:\n{str(e)}"))
            self.root.after(0, lambda: self.scan_btn.config(state='normal'))

    def _update_results(self):
        """更新结果显示"""
        # 更新统计信息
        self.stats_label.config(text=f"文件:{self.scan_statistics.scanned_files} 行数:{self.scan_statistics.total_lines} 匹配:{self.scan_statistics.total_matches}")

        # 清空并重新填充结果树
        self.result_tree.delete(*self.result_tree.get_children())

        # 按类型分组显示
        current_type = None
        for typ in DbObjectType:
            items = [r for r in self.scan_results if r.obj_type == typ]
            if items:
                # 添加类型节点
                parent = self.result_tree.insert('', tk.END, text=f"{typ.value}({len(items)})", values=('', '', '', ''))
                for r in items:
                    self.result_tree.insert(parent, tk.END, values=(
                        r.obj_type.value,
                        r.obj_name,
                        os.path.basename(r.file_path),
                        r.line_number
                    ))

        # 展开所有节点
        for item in self.result_tree.get_children():
            self.result_tree.item(item, open=True)

        # 更新汇总文本
        self.summary_text.config(state='normal')
        self.summary_text.delete(1.0, tk.END)

        for typ in DbObjectType:
            names = self.summary.get(typ, set())
            if names:
                self.summary_text.insert(tk.END, f"\n{typ.value} ({len(names)}):\n")
                self.summary_text.insert(tk.END, "  " + "\n  ".join(sorted(names)) + "\n")

        self.summary_text.config(state='disabled')

        # 打印到控制台
        Exporter.print_summary(self.scan_statistics, self.summary)

    def _show_result_detail(self, event):
        """显示结果详情"""
        selection = self.result_tree.selection()
        if not selection:
            return

        item = selection[0]
        values = self.result_tree.item(item, 'values')
        if not values or not values[3]:  # 没有行号表示是父节点
            return

        # 找到对应的结果
        for r in self.scan_results:
            if (r.obj_type.value == values[0] and
                r.obj_name == values[1] and
                os.path.basename(r.file_path) == values[2] and
                r.line_number == values[3]):
                detail = f"""文件: {r.file_path}
行号: {r.line_number}
类型: {r.obj_type.value}
对象: {r.obj_name}
规则: {r.rule_name}

代码内容:
{r.line_content}
"""
                messagebox.showinfo("结果详情", detail)
                break

    def _enable_all_rules(self):
        """启用所有规则"""
        for rule in self.rule_manager.rules + self.rule_manager.custom_rules:
            rule.enabled = True
        self._populate_rules()

    def _disable_all_rules(self):
        """禁用所有规则"""
        for rule in self.rule_manager.rules + self.rule_manager.custom_rules:
            rule.enabled = False
        self._populate_rules()

    def _add_custom_rule(self):
        """添加自定义规则"""
        dialog = CustomRuleDialog(self.root, self.rule_manager)
        if dialog.result:
            self.rule_manager.add_custom_rule(dialog.result)
            self._populate_rules()


class CustomRuleDialog:
    """自定义规则对话框"""

    def __init__(self, parent, rule_manager):
        self.result = None
        self.rule_manager = rule_manager

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("添加自定义规则")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # 创建表单
        frame = ttk.Frame(self.dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # 规则名称
        ttk.Label(frame, text="规则名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(frame, width=40)
        self.name_entry.grid(row=0, column=1, pady=5)

        # 对象类型
        ttk.Label(frame, text="对象类型:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.type_var = tk.StringVar(value="TABLE")
        type_combo = ttk.Combobox(frame, textvariable=self.type_var, width=38,
                                   values=[t.value for t in DbObjectType], state='readonly')
        type_combo.grid(row=1, column=1, pady=5)

        # 正则表达式
        ttk.Label(frame, text="正则表达式:").grid(row=2, column=0, sticky=tk.NW, pady=5)
        self.pattern_text = scrolledtext.ScrolledText(frame, width=40, height=8)
        self.pattern_text.grid(row=2, column=1, pady=5)

        # 描述
        ttk.Label(frame, text="描述:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.desc_entry = ttk.Entry(frame, width=40)
        self.desc_entry.grid(row=3, column=1, pady=5)

        # 按钮
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(btn_frame, text="确定", command=self._ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)

        # 常用模式说明
        help_frame = ttk.LabelFrame(frame, text="常用模式", padding=5)
        help_frame.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=10)

        patterns = [
            ("表名匹配", r"([A-Z_][A-Z0-9_]*(?:\.[A-Z_][A-Z0-9_]*)?)"),
            ("包.过程", r"([A-Z_][A-Z0-9_]*)\.([A-Z_][A-Z0-9_]*)"),
            ("序列引用", r"([A-Z_][A-Z0-9_]*)\.(NEXTVAL|CURRVAL)"),
        ]

        for i, (name, pattern) in enumerate(patterns):
            ttk.Label(help_frame, text=f"{name}:").grid(row=i, column=0, sticky=tk.W)
            ttk.Label(help_frame, text=pattern, foreground='blue').grid(row=i, column=1, sticky=tk.W)

        self.dialog.wait_window()

    def _ok(self):
        """确定"""
        name = self.name_entry.get().strip()
        pattern = self.pattern_text.get(1.0, tk.END).strip()

        if not name or not pattern:
            messagebox.showwarning("警告", "请填写规则名称和正则表达式！")
            return

        # 检查是否已存在
        if any(r.name == name for r in self.rule_manager.rules + self.rule_manager.custom_rules):
            messagebox.showwarning("警告", "规则名称已存在！")
            return

        # 测试正则
        try:
            import re
            re.compile(pattern)
        except re.error as e:
            messagebox.showwarning("警告", f"正则表达式错误:\n{str(e)}")
            return

        self.result = Rule(
            name=name,
            pattern=pattern,
            obj_type=DbObjectType(self.type_var.get()),
            description=self.desc_entry.get().strip(),
            enabled=True,
            priority=10  # 自定义规则优先级较低
        )

        self.dialog.destroy()


def main():
    """主入口"""
    root = tk.Tk()
    app = ScannerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
