<?php
require __DIR__ . '/bootstrap.php';

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = $_POST['username'] ?? '';
    $password = $_POST['password'] ?? '';
    try {
        $stmt = db()->prepare('SELECT id, username, role FROM users WHERE username = ? AND password = ?');
        $stmt->execute([$username, $password]);
        $user = $stmt->fetch();
        if ($user) {
            session_regenerate_id(true);
            $_SESSION['user'] = $user;
            header('Location: /');
            exit;
        }
        $error = '用户名或密码错误';
    } catch (Throwable $e) {
        $error = '数据库错误：' . $e->getMessage();
    }
}

$errorHtml = $error ? '<p>' . h($error) . '</p>' : '';
$body = <<<HTML
<div class="card">
  {$errorHtml}
  <form method="post">
    <label>用户名 <input name="username" autocomplete="username" required></label>
    <label>密码 <input name="password" type="password" autocomplete="current-password" required></label>
    <button type="submit">登录</button>
  </form>
</div>
HTML;
page('登录', $body);
