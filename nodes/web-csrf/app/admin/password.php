<?php
require dirname(__DIR__) . '/bootstrap.php';
require_lab_feature('csrf');

$user = require_admin();
$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $password = $_POST['password'] ?? '';
    if ($password !== '') {
        $stmt = db()->prepare('UPDATE users SET password = ? WHERE username = ?');
        $stmt->execute([$password, $user['username']]);
        $message = '密码已修改';
    }
}
$stmt = db()->prepare('SELECT password FROM users WHERE username = ?');
$stmt->execute([$user['username']]);
$passwordChanged = $stmt->fetchColumn() !== 'admin123';
$flag = $passwordChanged
    ? db()->query("SELECT flag FROM secrets WHERE name = 'csrf'")->fetchColumn()
    : '尚未完成改密';
$body = <<<HTML
<div class="card">
  <p>{$message}</p>
  <p>FLAG_CSRF={$flag}</p>
  <form method="post">
    <label>新密码 <input type="password" name="password" required></label>
    <button type="submit">修改密码</button>
  </form>
</div>
HTML;
page('修改密码', $body);
