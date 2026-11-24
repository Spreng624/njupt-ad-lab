<?php
require __DIR__ . '/bootstrap.php';
require_lab_feature('xss');

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $author = trim($_POST['author'] ?? 'guest');
    $comment = $_POST['body'] ?? '';
    if ($comment !== '') {
        $stmt = db()->prepare('INSERT INTO comments (author, body) VALUES (?, ?)');
        $stmt->execute([$author, $comment]);
    }
    header('Location: /comment.php');
    exit;
}

$comments = db()->query('SELECT author, body, created_at FROM comments ORDER BY id DESC')->fetchAll();
$items = '';
foreach ($comments as $row) {
    // 故意不转义留言内容。
    $items .= '<li><strong>' . h($row['author']) . '</strong> '
        . '<small>' . h($row['created_at']) . '</small><br>' . $row['body'] . '</li>';
}
$body = <<<HTML
<div class="card">
  <form method="post">
    <label>昵称 <input name="author" value="guest"></label>
    <label>留言 <textarea name="body" rows="4" required></textarea></label>
    <button type="submit">发布</button>
  </form>
</div>
<div class="card"><ul>{$items}</ul></div>
HTML;
page('留言板', $body);
