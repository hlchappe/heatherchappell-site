<?php
/* POST api/signout.php -> signs this phone out (the data on the server stays). */
require_once __DIR__ . '/common.php';
wk_noindex();
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { http_response_code(405); exit; }
wk_sign_out($APP);
header('Cache-Control: no-store');
header('Location: ../', true, 303);
