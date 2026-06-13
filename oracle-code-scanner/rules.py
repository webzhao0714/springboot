"""
规则配置模块 - 管理扫描规则和预置Oracle规则
"""

import re
import json
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


class DbObjectType(Enum):
    """数据库对象类型"""
    TABLE = "TABLE"
    VIEW = "VIEW"
    PROCEDURE = "PROCEDURE"
    FUNCTION = "FUNCTION"
    PACKAGE = "PACKAGE"
    SEQUENCE = "SEQUENCE"
    TRIGGER = "TRIGGER"
    SYNONYM = "SYNONYM"
    INDEX = "INDEX"
    TYPE = "TYPE"


@dataclass
class Rule:
    """扫描规则"""
    name: str
    pattern: str  # 正则表达式
    obj_type: DbObjectType
    description: str = ""
    enabled: bool = True
    priority: int = 5
    db_type: str = "ORACLE"

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "pattern": self.pattern,
            "obj_type": self.obj_type.value,
            "description": self.description,
            "enabled": self.enabled,
            "priority": self.priority,
            "db_type": self.db_type
        }

    @classmethod
    def from_dict(cls, d: dict) -> 'Rule':
        return cls(
            name=d["name"],
            pattern=d["pattern"],
            obj_type=DbObjectType(d["obj_type"]),
            description=d.get("description", ""),
            enabled=d.get("enabled", True),
            priority=d.get("priority", 5),
            db_type=d.get("db_type", "ORACLE")
        )


class DefaultRules:
    """预置Oracle规则"""

    @staticmethod
    def get_all() -> List[Rule]:
        """获取所有预置规则"""
        return [
            # ========== 表相关 ==========
            Rule(
                name="INSERT_INTO_TABLE",
                pattern=r'(?i)INSERT\s+INTO\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TABLE,
                description="INSERT INTO 语句中的表名",
                priority=1
            ),
            Rule(
                name="UPDATE_TABLE",
                pattern=r'(?i)UPDATE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)\s+SET',
                obj_type=DbObjectType.TABLE,
                description="UPDATE 语句中的表名",
                priority=1
            ),
            Rule(
                name="DELETE_FROM_TABLE",
                pattern=r'(?i)DELETE\s+FROM\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TABLE,
                description="DELETE FROM 语句中的表名",
                priority=1
            ),
            Rule(
                name="SELECT_FROM_TABLE",
                pattern=r'(?i)FROM\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)(?:\s|$|WHERE|JOIN|ORDER|GROUP)',
                obj_type=DbObjectType.TABLE,
                description="SELECT FROM 语句中的表名",
                priority=2
            ),
            Rule(
                name="JOIN_TABLE",
                pattern=r'(?i)JOIN\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TABLE,
                description="JOIN 语句中的表名",
                priority=1
            ),
            Rule(
                name="CREATE_TABLE",
                pattern=r'(?i)CREATE\s+TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TABLE,
                description="CREATE TABLE 语句中的表名",
                priority=1
            ),
            Rule(
                name="ALTER_TABLE",
                pattern=r'(?i)ALTER\s+TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TABLE,
                description="ALTER TABLE 语句中的表名",
                priority=1
            ),
            Rule(
                name="DROP_TABLE",
                pattern=r'(?i)DROP\s+TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TABLE,
                description="DROP TABLE 语句中的表名",
                priority=1
            ),
            Rule(
                name="TRUNCATE_TABLE",
                pattern=r'(?i)TRUNCATE\s+TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TABLE,
                description="TRUNCATE TABLE 语句中的表名",
                priority=1
            ),

            # ========== 视图相关 ==========
            Rule(
                name="CREATE_VIEW",
                pattern=r'(?i)CREATE\s+(?:OR\s+REPLACE\s+)?VIEW\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.VIEW,
                description="CREATE VIEW 语句中的视图名",
                priority=1
            ),

            # ========== 存储过程相关 ==========
            Rule(
                name="CALL_PROCEDURE",
                pattern=r'(?i)CALL\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.PROCEDURE,
                description="CALL 语句调用的存储过程",
                priority=1
            ),
            Rule(
                name="EXEC_PROCEDURE",
                pattern=r'(?i)EXEC\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.PROCEDURE,
                description="EXEC 语句调用的存储过程",
                priority=1
            ),
            Rule(
                name="BEGIN_PROCEDURE",
                pattern=r'(?i)BEGIN\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)\s*\(',
                obj_type=DbObjectType.PROCEDURE,
                description="BEGIN...END 块中调用的存储过程",
                priority=2
            ),

            # ========== 包相关 ==========
            Rule(
                name="PACKAGE_REFERENCE",
                pattern=r'(?i)([a-zA-Z_][a-zA-Z0-9_]*)\.([a-zA-Z_][a-zA-Z0-9_]*)\s*\(',
                obj_type=DbObjectType.PACKAGE,
                description="包.过程/函数 调用格式",
                priority=3
            ),
            Rule(
                name="CREATE_PACKAGE",
                pattern=r'(?i)CREATE\s+(?:OR\s+REPLACE\s+)?PACKAGE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.PACKAGE,
                description="CREATE PACKAGE 语句中的包名",
                priority=1
            ),
            Rule(
                name="CREATE_PACKAGE_BODY",
                pattern=r'(?i)CREATE\s+(?:OR\s+REPLACE\s+)?PACKAGE\s+BODY\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.PACKAGE,
                description="CREATE PACKAGE BODY 语句中的包名",
                priority=1
            ),

            # ========== 序列相关 ==========
            Rule(
                name="CREATE_SEQUENCE",
                pattern=r'(?i)CREATE\s+SEQUENCE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.SEQUENCE,
                description="CREATE SEQUENCE 语句中的序列名",
                priority=1
            ),
            Rule(
                name="NEXTVAL_SEQ",
                pattern=r'(?i)([a-zA-Z_][a-zA-Z0-9_]*)\.NEXTVAL',
                obj_type=DbObjectType.SEQUENCE,
                description="序列.NEXTVAL 引用",
                priority=1
            ),
            Rule(
                name="CURRVAL_SEQ",
                pattern=r'(?i)([a-zA-Z_][a-zA-Z0-9_]*)\.CURRVAL',
                obj_type=DbObjectType.SEQUENCE,
                description="序列.CURRVAL 引用",
                priority=1
            ),

            # ========== 触发器相关 ==========
            Rule(
                name="CREATE_TRIGGER",
                pattern=r'(?i)CREATE\s+(?:OR\s+REPLACE\s+)?TRIGGER\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TRIGGER,
                description="CREATE TRIGGER 语句中的触发器名",
                priority=1
            ),

            # ========== 函数相关 ==========
            Rule(
                name="CREATE_FUNCTION",
                pattern=r'(?i)CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.FUNCTION,
                description="CREATE FUNCTION 语句中的函数名",
                priority=1
            ),

            # ========== 类型相关 ==========
            Rule(
                name="CREATE_TYPE",
                pattern=r'(?i)CREATE\s+(?:OR\s+REPLACE\s+)?TYPE\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)',
                obj_type=DbObjectType.TYPE,
                description="CREATE TYPE 语句中的类型名",
                priority=1
            ),

            # ========== Java中常见的SQL写法 ==========
            Rule(
                name="PREPARED_STATEMENT",
                pattern=r'"(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|TRUNCATE)\s+[^"]*"',
                obj_type=DbObjectType.TABLE,
                description="PreparedStatement 中的SQL语句",
                priority=3
            ),
            Rule(
                name="MYBATIS_SELECT",
                pattern=r'<select[^>]*id=["\']([^"\']+)["\'][^>]*>[\s\S]*?</select>',
                obj_type=DbObjectType.TABLE,
                description="MyBatis select 标签中的表引用",
                priority=4
            ),
            Rule(
                name="MYBATIS_INSERT",
                pattern=r'<insert[^>]*id=["\']([^"\']+)["\'][^>]*>[\s\S]*?</insert>',
                obj_type=DbObjectType.TABLE,
                description="MyBatis insert 标签中的表引用",
                priority=4
            ),
            Rule(
                name="MYBATIS_UPDATE",
                pattern=r'<update[^>]*id=["\']([^"\']+)["\'][^>]*>[\s\S]*?</update>',
                obj_type=DbObjectType.TABLE,
                description="MyBatis update 标签中的表引用",
                priority=4
            ),
            Rule(
                name="MYBATIS_DELETE",
                pattern=r'<delete[^>]*id=["\']([^"\']+)["\'][^>]*>[\s\S]*?</delete>',
                obj_type=DbObjectType.TABLE,
                description="MyBatis delete 标签中的表引用",
                priority=4
            ),

            # ========== Hibernate相关 ==========
            Rule(
                name="HIBERNATE_NAMED_QUERY",
                pattern=r'name=["\']([^"\']+)["\'][^>]*>(?:[\s\S]*?)</named-query>',
                obj_type=DbObjectType.TABLE,
                description="Hibernate named-query 中的SQL",
                priority=4
            ),

            # ========== JPA相关 ==========
            Rule(
                name="JPA_NAMED_QUERY",
                pattern=r'@NamedQuery\s*\([^)]*name\s*=\s*["\']([^"\']+)["\']',
                obj_type=DbObjectType.TABLE,
                description="@NamedQuery 注解中的SQL",
                priority=4
            ),
            Rule(
                name="JPA_NATIVE_QUERY",
                pattern=r'@NamedNativeQuery\s*\([^)]*name\s*=\s*["\']([^"\']+)["\']',
                obj_type=DbObjectType.TABLE,
                description="@NamedNativeQuery 注解中的SQL",
                priority=4
            ),

            # ========== JDBC模板 ==========
            Rule(
                name="JDBC_SQL_TEMPLATE",
                pattern=r'jdbcTemplate\.(execute|query|update|batchUpdate)\s*\(\s*"([^"]+)"',
                obj_type=DbObjectType.TABLE,
                description="JdbcTemplate 方法中的SQL",
                priority=3
            ),

            # ========== iBatis相关 ==========
            Rule(
                name="IBATIS_SQL_MAP",
                pattern=r'<![CDATA[\s*(SELECT|INSERT|UPDATE|DELETE)[^]]*]]>',
                obj_type=DbObjectType.TABLE,
                description="iBatis SQL Map 中的SQL",
                priority=4
            ),
        ]


class RuleManager:
    """规则管理器"""

    def __init__(self):
        self.rules: List[Rule] = []
        self.custom_rules: List[Rule] = []

    def load_default_rules(self):
        """加载预置规则"""
        self.rules = DefaultRules.get_all()

    def add_custom_rule(self, rule: Rule):
        """添加自定义规则"""
        self.custom_rules.append(rule)

    def remove_custom_rule(self, name: str):
        """移除自定义规则"""
        self.custom_rules = [r for r in self.custom_rules if r.name != name]

    def get_enabled_rules(self) -> List[Rule]:
        """获取所有启用的规则"""
        return [r for r in self.rules + self.custom_rules if r.enabled]

    def toggle_rule(self, name: str, enabled: bool):
        """开关规则"""
        for r in self.rules + self.custom_rules:
            if r.name == name:
                r.enabled = enabled
                break

    def export_rules(self, filepath: str):
        """导出规则到JSON文件"""
        all_rules = [r.to_dict() for r in self.rules + self.custom_rules]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(all_rules, f, ensure_ascii=False, indent=2)

    def import_rules(self, filepath: str):
        """从JSON文件导入规则"""
        with open(filepath, 'r', encoding='utf-8') as f:
            rules_data = json.load(f)
        for rd in rules_data:
            rule = Rule.from_dict(rd)
            # 检查是否已存在
            if not any(r.name == rule.name for r in self.rules):
                self.custom_rules.append(rule)

    def to_json(self) -> str:
        """导出为JSON字符串"""
        all_rules = [r.to_dict() for r in self.rules + self.custom_rules]
        return json.dumps(all_rules, ensure_ascii=False, indent=2)
