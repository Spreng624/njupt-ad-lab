<?php
require __DIR__ . '/bootstrap.php';
require_lab_feature('sqli');

$q = $_GET['q'] ?? '';
$rows = [];
$error = '';
try {
    // 故意使用字符串拼接，保留 SQL 注入入口。
    $sql = "SELECT id, name, description FROM products WHERE name LIKE '%{$q}%'";
    $rows = db()->query($sql)->fetchAll();
} catch (Throwable $e) {
    $error = $e->getMessage();
}

$items = '';
foreach ($rows as $row) {
    $items .= '<li>' . h($row['id']) . ' - ' . h($row['name']) . ' - ' . h($row['description']) . '</li>';
}
$errorHtml = $error ? '<p>查询错误：' . h($error) . '</p>' : '';
$body = <<<HTML
<div class="card">
  <form method="get">
    <label>搜索商品 <input name="q" value="{$q}"></label>
    <button type="submit">搜索</button>
  </form>
  {$errorHtml}
  <ul>{$items}</ul>
</div>
HTML;
page('商品搜索', $body);
