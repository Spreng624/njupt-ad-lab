<?php
require __DIR__ . '/bootstrap.php';
require_lab_feature('idor');
$user = require_login();
$id = (int) ($_GET['id'] ?? 0);
$stmt = db()->prepare('SELECT id, user_id, item, flag FROM orders WHERE id = ?');
$stmt->execute([$id]);
$order = $stmt->fetch();
$content = $order
    ? '<p>订单：' . h($order['item']) . '</p><p>' . h($order['flag'] ?? '无 flag') . '</p>'
    : '<p>订单不存在</p>';
$body = '<div class="card">' . $content . '</div>';
page('订单详情', $body);
