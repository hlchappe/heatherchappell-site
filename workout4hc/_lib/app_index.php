<?php
/* The app page for one person: no sign-in (Heather, Dec 22). $APP is 'hc' (Heather) or 'eg' (Edwin). */
require_once __DIR__ . '/common.php';
wk_noindex();
@unlink(wk_data_dir() . '/setup-code.txt');   // left over from the passcode version
header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-cache');
header('X-WK-App: 1');
readfile(dirname(__DIR__, 2) . '/workout4' . $APP . '/_app.html');
