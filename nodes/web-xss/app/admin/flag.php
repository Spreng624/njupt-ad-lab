<?php
require dirname(__DIR__) . '/bootstrap.php';
require_lab_feature('xss');
require_admin();
$flag = db()->query("SELECT flag FROM secrets WHERE name = 'xss'")->fetchColumn();
page('管理员控制台', '<div class="card"><p>FLAG_XSS=' . h($flag) . '</p></div>');
