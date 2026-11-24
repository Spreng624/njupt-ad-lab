<?php
require __DIR__ . '/bootstrap.php';
require_lab_feature('upload');

$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['file'])) {
    if ($_FILES['file']['error'] !== UPLOAD_ERR_OK) {
        $message = '上传失败：' . $_FILES['file']['error'];
    } else {
        $name = basename($_FILES['file']['name']);
        $target = __DIR__ . '/uploads/' . $name;
        if (move_uploaded_file($_FILES['file']['tmp_name'], $target)) {
            chmod($target, 0644);
            $message = '上传成功：<a href="/uploads/' . h($name) . '">/uploads/' . h($name) . '</a>';
        } else {
            $message = '保存失败';
        }
    }
}
$body = <<<HTML
<div class="card">
  <p>选择一个文件上传（未限制扩展名）。</p>
  <form method="post" enctype="multipart/form-data">
    <input type="file" name="file" required>
    <button type="submit">上传</button>
  </form>
  <p>{$message}</p>
</div>
HTML;
page('文件上传', $body);
