<?php
/* api/thumb.php?f=SQ1.jpg -> one exercise picture, signed-in only. Names must match a thumb in ex.json. */
require_once __DIR__ . '/common.php';
wk_noindex();
if (!wk_person($APP)) { http_response_code(401); header('Cache-Control: no-store'); exit; }
$f = (string)($_GET['f'] ?? '');
if (!preg_match('/^[A-Za-z0-9_-]{1,40}\.jpg$/', $f) || !isset(wk_thumb_names()[$f])) { http_response_code(404); exit; }
$path = wk_data_dir() . '/thumbs/' . $f;
if (!is_file($path)) { http_response_code(404); header('Cache-Control: no-store'); exit; }
$etag = '"' . md5_file($path) . '"';
header('ETag: ' . $etag);
header('Cache-Control: private, max-age=31536000, immutable');
if (($_SERVER['HTTP_IF_NONE_MATCH'] ?? '') === $etag) { http_response_code(304); exit; }
header('Content-Type: image/jpeg');
header('Content-Length: ' . filesize($path));
readfile($path);
