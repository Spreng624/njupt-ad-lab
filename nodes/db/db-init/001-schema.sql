CREATE DATABASE IF NOT EXISTS webattack CHARACTER SET utf8mb4;
USE webattack;

CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(64) UNIQUE NOT NULL,
  password VARCHAR(128) NOT NULL,
  role VARCHAR(16) NOT NULL
);

CREATE TABLE products (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(128) NOT NULL,
  description TEXT NOT NULL
);

CREATE TABLE secrets (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(64) NOT NULL,
  flag VARCHAR(128) NOT NULL
);

CREATE TABLE comments (
  id INT PRIMARY KEY AUTO_INCREMENT,
  author VARCHAR(64) NOT NULL,
  body TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  item VARCHAR(128) NOT NULL,
  flag VARCHAR(128) DEFAULT NULL
);

INSERT INTO users (username, password, role) VALUES
  ('admin', 'admin123', 'admin'),
  ('alice', 'alice123', 'user');

INSERT INTO products (name, description) VALUES
  ('笔记本', '课程实验用品'),
  ('安全手册', '内部学习资料');

INSERT INTO secrets (name, flag) VALUES
  ('sqli', CONCAT('flag{', UUID(), '}')),
  ('csrf', CONCAT('flag{', UUID(), '}')),
  ('xss', CONCAT('flag{', UUID(), '}')),
  ('upload', CONCAT('flag{', UUID(), '}'));

INSERT INTO orders (user_id, item, flag) VALUES
  (2, '普通笔记本', NULL),
  (1, '管理员采购单', CONCAT('flag{', UUID(), '}'));

INSERT INTO comments (author, body) VALUES ('alice', '欢迎来到留言板。');

GRANT ALL PRIVILEGES ON webattack.* TO 'labapp'@'%';
FLUSH PRIVILEGES;
