CREATE DATABASE IF NOT EXISTS house_leads
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE house_leads;
SET NAMES utf8mb4;
SET character_set_client = utf8mb4;
SET character_set_connection = utf8mb4;
SET character_set_results = utf8mb4;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  real_name VARCHAR(50) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('admin','customer_consultant','designer','finance') NOT NULL DEFAULT 'customer_consultant',
  status ENUM('enabled','disabled') NOT NULL DEFAULT 'enabled',
  phone VARCHAR(20) NULL,
  email VARCHAR(120) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS customer_segments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  code VARCHAR(50) NOT NULL UNIQUE,
  description VARCHAR(255) NOT NULL,
  color VARCHAR(20) NOT NULL DEFAULT '#3b82f6',
  sort_order INT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS leads (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_name VARCHAR(50) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  source VARCHAR(50) NOT NULL,
  city VARCHAR(50) NULL,
  community VARCHAR(100) NULL,
  address VARCHAR(255) NULL,
  house_type VARCHAR(50) NULL,
  area INT NULL,
  budget DECIMAL(12,2) NULL,
  expected_amount DECIMAL(12,2) NULL,
  remarks TEXT NULL,
  stage ENUM('new','assigned','measured','quoted','signed','closed') NOT NULL DEFAULT 'new',
  assigned_user_id INT NULL,
  customer_segment_id INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_leads_phone (phone),
  INDEX idx_leads_stage (stage),
  CONSTRAINT fk_leads_user FOREIGN KEY (assigned_user_id) REFERENCES users(id) ON DELETE SET NULL,
  CONSTRAINT fk_leads_segment FOREIGN KEY (customer_segment_id) REFERENCES customer_segments(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS measurement_appointments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  lead_id INT NOT NULL,
  designer_id INT NULL,
  appointment_at DATETIME NOT NULL,
  status ENUM('scheduled','completed','canceled') NOT NULL DEFAULT 'scheduled',
  address VARCHAR(255) NULL,
  notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_appointments_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE RESTRICT,
  CONSTRAINT fk_appointments_designer FOREIGN KEY (designer_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS quote_plans (
  id INT AUTO_INCREMENT PRIMARY KEY,
  lead_id INT NOT NULL,
  designer_id INT NULL,
  version VARCHAR(20) NOT NULL DEFAULT 'V1',
  amount DECIMAL(12,2) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
  status ENUM('draft','sent','approved','rejected') NOT NULL DEFAULT 'draft',
  items_json TEXT NOT NULL,
  notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_quotes_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE RESTRICT,
  CONSTRAINT fk_quotes_designer FOREIGN KEY (designer_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS contracts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  lead_id INT NOT NULL,
  quote_plan_id INT NULL,
  contract_no VARCHAR(50) NOT NULL UNIQUE,
  signed_at DATETIME NOT NULL,
  amount DECIMAL(12,2) NOT NULL DEFAULT 0,
  deposit_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
  status ENUM('draft','signed','fulfilled','void') NOT NULL DEFAULT 'draft',
  notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_contracts_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE RESTRICT,
  CONSTRAINT fk_contracts_quote FOREIGN KEY (quote_plan_id) REFERENCES quote_plans(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS followup_tasks (
  id INT AUTO_INCREMENT PRIMARY KEY,
  lead_id INT NOT NULL,
  contract_id INT NULL,
  owner_user_id INT NULL,
  followup_date DATE NOT NULL,
  content VARCHAR(255) NOT NULL,
  result VARCHAR(255) NULL,
  status ENUM('pending','done') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_followup_date (followup_date),
  CONSTRAINT fk_followups_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE RESTRICT,
  CONSTRAINT fk_followups_contract FOREIGN KEY (contract_id) REFERENCES contracts(id) ON DELETE SET NULL,
  CONSTRAINT fk_followups_owner FOREIGN KEY (owner_user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_targets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  target_month VARCHAR(7) NOT NULL,
  target_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
  achieved_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_sales_target_user_month (user_id, target_month),
  CONSTRAINT fk_targets_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS communication_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  lead_id INT NOT NULL,
  user_id INT NULL,
  contact_time DATETIME NOT NULL,
  channel VARCHAR(20) NOT NULL,
  content VARCHAR(255) NOT NULL,
  outcome VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_logs_lead FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE RESTRICT,
  CONSTRAINT fk_logs_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO users (id, username, real_name, password_hash, role, status, phone, email) VALUES
(1, 'admin', '系统管理员', 'will_be_repaired_by_backend', 'admin', 'enabled', '13800000000', 'admin@example.com'),
(2, 'consultant1', '李梅', 'will_be_repaired_by_backend', 'customer_consultant', 'enabled', '13800001001', 'limei@example.com'),
(3, 'designer1', '周岚', 'will_be_repaired_by_backend', 'designer', 'enabled', '13800001002', 'zhoulan@example.com'),
(4, 'finance1', '王凯', 'will_be_repaired_by_backend', 'finance', 'enabled', '13800001003', 'wangkai@example.com')
ON DUPLICATE KEY UPDATE real_name = VALUES(real_name), role = VALUES(role), status = VALUES(status);

INSERT INTO customer_segments (id, name, code, description, color, sort_order) VALUES
(1, '高意向', 'high_intent', '已明确装修时间和预算', '#0ea5e9', 1),
(2, '待激活', 'pending_activation', '已留资但需持续跟进', '#10b981', 2),
(3, '沉睡', 'sleeping', '长期未响应，需要唤醒', '#f59e0b', 3),
(4, '转介绍', 'referral', '存在复购或转介绍机会', '#ef4444', 4)
ON DUPLICATE KEY UPDATE description = VALUES(description), color = VALUES(color), sort_order = VALUES(sort_order);

INSERT INTO leads (id, customer_name, phone, source, city, community, address, house_type, area, budget, expected_amount, remarks, stage, assigned_user_id, customer_segment_id) VALUES
(1, '陈女士', '13800000001', '抖音线索', '上海', '云锦华庭', '上海市静安区云锦华庭3号楼', '三居室', 108, 180000, 165000, '计划三周内量房，关注收纳和灯光。', 'assigned', 2, 1),
(2, '林先生', '13800000002', '小区地推', '杭州', '悦府', '杭州市滨江区悦府18幢', '两居室', 89, 120000, 108000, '已出一次报价，仍在对比材料方案。', 'quoted', 2, 2),
(3, '赵女士', '13800000003', '老客户转介绍', '苏州', '湖滨首府', '苏州市工业园区湖滨首府9栋', '四居室', 132, 260000, 245000, '老客户转介绍，合同已签，等待开工。', 'signed', 2, 4)
ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;

INSERT INTO measurement_appointments (id, lead_id, designer_id, appointment_at, status, address, notes) VALUES
(1, 1, 3, DATE_ADD(NOW(), INTERVAL 1 DAY), 'scheduled', '上海市静安区云锦华庭3号楼', '周末上门量房，关注儿童房定制。')
ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;

INSERT INTO quote_plans (id, lead_id, designer_id, version, amount, discount_amount, status, items_json, notes) VALUES
(1, 2, 3, 'V2', 112800, 6800, 'sent', '["全屋硬装","主材升级","灯光优化"]', '增加了收纳柜与玄关灯带。')
ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;

INSERT INTO contracts (id, lead_id, quote_plan_id, contract_no, signed_at, amount, deposit_amount, status, notes) VALUES
(1, 3, 1, 'HT202605090001', DATE_SUB(NOW(), INTERVAL 3 DAY), 245000, 50000, 'signed', '首期款已确认。')
ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;

INSERT INTO followup_tasks (id, lead_id, contract_id, owner_user_id, followup_date, content, result, status) VALUES
(1, 1, NULL, 2, DATE_SUB(CURDATE(), INTERVAL 1 DAY), '确认量房时间并发送到场清单', '客户确认周末到场', 'done'),
(2, 2, NULL, 2, CURDATE(), '回访报价版本，确认预算浮动区间', NULL, 'pending'),
(3, 3, 1, 2, DATE_ADD(CURDATE(), INTERVAL 5 DAY), '提醒开工前确认施工节点', '待回访', 'pending')
ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;

INSERT INTO sales_targets (id, user_id, target_month, target_amount, achieved_amount) VALUES
(1, 2, DATE_FORMAT(CURDATE(), '%Y-%m'), 120000, 245000),
(2, 3, DATE_FORMAT(CURDATE(), '%Y-%m'), 80000, 0),
(3, 4, DATE_FORMAT(CURDATE(), '%Y-%m'), 150000, 0)
ON DUPLICATE KEY UPDATE target_amount = VALUES(target_amount), achieved_amount = VALUES(achieved_amount);

INSERT INTO communication_logs (id, lead_id, user_id, contact_time, channel, content, outcome) VALUES
(1, 1, 2, DATE_SUB(NOW(), INTERVAL 26 HOUR), '电话', '介绍量房流程与上门准备事项', '客户愿意安排周末量房'),
(2, 2, 2, DATE_SUB(NOW(), INTERVAL 2 DAY), '微信', '发送报价方案与材料说明', '客户在对比不同方案')
ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;
