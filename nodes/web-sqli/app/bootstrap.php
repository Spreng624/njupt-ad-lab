<?php
declare(strict_types=1);

ini_set('session.cookie_httponly', '0');
ini_set('session.cookie_samesite', 'Lax');
session_start();

function db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }
    $host = getenv('DB_HOST') ?: '10.31.50.20';
    $name = getenv('DB_NAME') ?: 'webattack';
    $user = getenv('DB_USER') ?: 'labapp';
    $pass = getenv('DB_PASS') ?: 'labapp123';
    $dsn = "mysql:host={$host};dbname={$name};charset=utf8mb4";
    $pdo = new PDO($dsn, $user, $pass, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);
    return $pdo;
}

function h(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
}

function lab_feature_enabled(string $name): bool
{
    $configured = trim((string) getenv('LAB_WEB_FEATURE'));
    if ($configured === '') {
        return true;
    }
    $features = array_filter(array_map('trim', explode(',', $configured)));
    return in_array($name, $features, true);
}

function require_lab_feature(string $name): void
{
    if (!lab_feature_enabled($name)) {
        http_response_code(404);
        echo "feature not available in this scenario\n";
        exit;
    }
}

function current_user(): ?array
{
    return $_SESSION['user'] ?? null;
}

function require_login(): array
{
    $user = current_user();
    if ($user === null) {
        header('Location: /login.php');
        exit;
    }
    return $user;
}

function require_admin(): array
{
    $user = require_login();
    if (($user['role'] ?? '') !== 'admin') {
        http_response_code(403);
        echo "admin only\n";
        exit;
    }
    return $user;
}

function page(string $title, string $body): void
{
    $user = current_user();
    $who = $user ? h($user['username']) . ' / ' . h($user['role']) : 'guest';
    $links = '<a href="/">首页</a>';
    if (lab_feature_enabled('sqli')) {
        $links .= '<a href="/search.php">搜索</a>';
    }
    if (lab_feature_enabled('xss')) {
        $links .= '<a href="/comment.php">留言板</a>';
    }
    if (lab_feature_enabled('idor')) {
        $links .= '<a href="/orders.php?id=1">订单</a>';
    }
    if (lab_feature_enabled('ssrf')) {
        $links .= '<a href="/fetch.php">URL 抓取</a>';
    }
    if (lab_feature_enabled('upload')) {
        $links .= '<a href="/upload.php">上传</a>';
    }
    $links .= '<a href="/logout.php">退出</a>';
    echo <<<HTML
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>{$title}</title>
  <style>
    body{font-family:system-ui,sans-serif;max-width:960px;margin:40px auto;padding:0 20px;background:#f4f6f8;color:#20252a}
    nav{display:flex;gap:14px;flex-wrap:wrap;margin:18px 0} a{color:#075ea8}
    .card{background:white;border:1px solid #d8dee4;border-radius:10px;padding:20px;margin:16px 0}
    input,textarea{width:100%;box-sizing:border-box;padding:9px;margin:6px 0 14px}
    button{padding:9px 16px} code{background:#eef2f5;padding:2px 5px}
  </style>
</head>
<body>
  <h1>{$title}</h1>
  <div>当前用户：{$who}</div>
  <nav>
    {$links}
  </nav>
  {$body}
</body>
</html>
HTML;
}
