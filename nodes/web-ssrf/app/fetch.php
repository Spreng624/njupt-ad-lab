<?php
require __DIR__ . '/bootstrap.php';
require_lab_feature('ssrf');

$url = $_GET['url'] ?? '';
$result = '';
$error = '';
if ($url !== '') {
    // 故意没有协议、主机、端口和回环地址限制。
    $result = @file_get_contents($url);
    if ($result === false) {
        $error = '抓取失败';
    }
}
$resultHtml = $result !== '' ? '<pre>' . h($result) . '</pre>' : '';
$errorHtml = $error ? '<p>' . h($error) . '</p>' : '';
$body = <<<HTML
<div class="card">
  <form method="get">
    <label>输入 URL <input name="url" value="{$url}" placeholder="http://app.lab.test/"></label>
    <button type="submit">抓取</button>
  </form>
  {$errorHtml}{$resultHtml}
</div>
HTML;
page('URL 抓取', $body);
