package cn.qlq.scanner.config;

import java.util.ArrayList;
import java.util.List;

/**
 * 扫描配置类
 */
public class ScanConfig {
    private List<String> scanDirectories = new ArrayList<>();
    private List<String> filePatterns = new ArrayList<>();
    private List<RuleConfig> rules = new ArrayList<>();
    private String outputFile;
    private boolean consoleOutput = true;

    public List<String> getScanDirectories() {
        return scanDirectories;
    }

    public void setScanDirectories(List<String> scanDirectories) {
        this.scanDirectories = scanDirectories;
    }

    public List<String> getFilePatterns() {
        return filePatterns;
    }

    public void setFilePatterns(List<String> filePatterns) {
        this.filePatterns = filePatterns;
    }

    public List<RuleConfig> getRules() {
        return rules;
    }

    public void setRules(List<RuleConfig> rules) {
        this.rules = rules;
    }

    public String getOutputFile() {
        return outputFile;
    }

    public void setOutputFile(String outputFile) {
        this.outputFile = outputFile;
    }

    public boolean isConsoleOutput() {
        return consoleOutput;
    }

    public void setConsoleOutput(boolean consoleOutput) {
        this.consoleOutput = consoleOutput;
    }

    public void addDirectory(String dir) {
        this.scanDirectories.add(dir);
    }

    public void addRule(RuleConfig rule) {
        this.rules.add(rule);
    }
}
