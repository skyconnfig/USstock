-- 创建数据库
CREATE DATABASE IF NOT EXISTS stock_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE stock_db;

-- 股票基本信息表
CREATE TABLE IF NOT EXISTS stocks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ticker VARCHAR(20) NOT NULL UNIQUE COMMENT '股票代码',
    name VARCHAR(200) COMMENT '股票名称',
    sector VARCHAR(100) COMMENT '行业板块',
    industry VARCHAR(100) COMMENT '行业',
    market_cap DOUBLE COMMENT '市值',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_ticker (ticker),
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='股票基本信息表';

-- 股票历史数据表
CREATE TABLE IF NOT EXISTS stock_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ticker VARCHAR(20) NOT NULL COMMENT '股票代码',
    date VARCHAR(20) NOT NULL COMMENT '交易日期',
    open DOUBLE NOT NULL COMMENT '开盘价',
    high DOUBLE NOT NULL COMMENT '最高价',
    low DOUBLE NOT NULL COMMENT '最低价',
    close DOUBLE NOT NULL COMMENT '收盘价',
    volume BIGINT NOT NULL COMMENT '成交量',
    dividends DOUBLE DEFAULT 0 COMMENT '股息',
    stock_splits DOUBLE DEFAULT 0 COMMENT '股票拆分',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY uk_ticker_date (ticker, date),
    INDEX idx_ticker (ticker),
    INDEX idx_date (date),
    INDEX idx_ticker_date (ticker, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='股票历史数据表';

-- 数据抓取日志表
CREATE TABLE IF NOT EXISTS data_fetch_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ticker VARCHAR(20) NOT NULL COMMENT '股票代码',
    status VARCHAR(20) NOT NULL COMMENT '状态: success/failed',
    message TEXT COMMENT '消息',
    records_count INT DEFAULT 0 COMMENT '记录数',
    fetch_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '抓取时间',
    INDEX idx_ticker (ticker),
    INDEX idx_fetch_time (fetch_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='数据抓取日志表';

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    email VARCHAR(100) NOT NULL UNIQUE COMMENT '邮箱',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    full_name VARCHAR(100) COMMENT '姓名',
    role VARCHAR(20) DEFAULT 'user' COMMENT '角色: admin/user',
    is_active TINYINT(1) DEFAULT 1 COMMENT '是否激活',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 插入一些示例股票数据
INSERT INTO stocks (ticker, name, sector, industry) VALUES
('AAPL', 'Apple Inc.', 'Technology', 'Consumer Electronics'),
('MSFT', 'Microsoft Corporation', 'Technology', 'Software'),
('GOOGL', 'Alphabet Inc.', 'Technology', 'Internet Content & Information'),
('AMZN', 'Amazon.com Inc.', 'Consumer Cyclical', 'Internet Retail'),
('TSLA', 'Tesla Inc.', 'Consumer Cyclical', 'Auto Manufacturers'),
('META', 'Meta Platforms Inc.', 'Technology', 'Internet Content & Information'),
('NVDA', 'NVIDIA Corporation', 'Technology', 'Semiconductors'),
('JPM', 'JPMorgan Chase & Co.', 'Financial Services', 'Banks - Diversified'),
('V', 'Visa Inc.', 'Financial Services', 'Credit Services'),
('WMT', 'Walmart Inc.', 'Consumer Defensive', 'Discount Stores')
ON DUPLICATE KEY UPDATE name=VALUES(name);
