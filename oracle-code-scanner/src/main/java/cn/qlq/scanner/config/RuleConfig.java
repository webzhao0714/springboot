package cn.qlq.scanner.config;

/**
 * 规则配置类
 */
public class RuleConfig {
    /**
     * 规则名称
     */
    private String name;
    
    /**
     * 规则描述
     */
    private String description;
    
    /**
     * 正则表达式模式
     */
    private String pattern;
    
    /**
     :q
     * 匹配类型: TABLE, PROCEDURE, PACKAGE, SEQUENCE, TRIGGER, VIEW, FUNCTION
     */
    private String type;
    
    /**
     :q
     * 是否启用
     */
    private boolean enabled = true;
    
    /**
     * 优先级 (1-10, 数字越小优先级越高)
     */
    private int priority = 5;
    
    /**
     * 所属数据库类型: ORACLE, MYSQL, ALL
     */
    private String databaseType = "ORACLE";

    public RuleConfig() {
    }

    public RuleConfig(String name, String pattern, String type) {
        this.name = name;
        this.pattern = pattern;
        this.type = type;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getPattern() {
        return pattern;
    }

    public void setPattern(String pattern) {
        this.pattern = pattern;
    }

    public String getType() {
        return type;
    }

    public void setType(String type) {
        this.type = type;
    }

    public boolean isEnabled() {
        return enabled;
    }

    public void setEnabled(boolean enabled) {
        this.enabled = enabled;
    }

    public int getPriority() {
        return priority;
    }

    public void setPriority(int priority) {
        this.priority = priority;
    }

    public String getDatabaseType() {
        return databaseType;
    }

    public void setDatabaseType(String databaseType) {
        this.databaseType = databaseType;
    }
}
