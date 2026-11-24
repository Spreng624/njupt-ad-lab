<?php
require __DIR__ . '/bootstrap.php';

$body = <<<HTML
<div class="card">
  <p>内部采购与资料平台。</p>
  <p>演示账号：<code>alice / alice123</code></p>
  <p><a href="/login.php">登录</a> · <a href="/fetch.php">URL 抓取</a></p>
</div>
HTML;
page('企业门户', $body);
