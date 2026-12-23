<?php
/* The app page for one person. Signed in: the app. Not signed in: the passcode screen. $APP is 'hc' or 'eg'. */
require_once __DIR__ . '/common.php';
wk_noindex();
$who = $APP === 'hc' ? 'Heather' : 'Edwin';
$err = '';

if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST' && isset($_POST['passcode'])) {
    if (!wk_rate_ok()) {
        $err = 'Too many tries. Wait 15 minutes and try again.';
    } elseif (wk_check_passcode(WK_APPS[$APP], (string)$_POST['passcode'])) {
        wk_sign_in($APP);
        header('Cache-Control: no-store');
        header('Location: ./', true, 303);
        exit;
    } else {
        wk_rate_fail();
        $err = 'That passcode didn’t match. Try again.';
    }
}

if (wk_person($APP)) {
    header('Content-Type: text/html; charset=utf-8');
    header('Cache-Control: no-cache');
    header('X-WK-App: 1');
    readfile(dirname(__DIR__, 2) . '/workout4' . $APP . '/_app.html');
    exit;
}

$setup = wk_accounts_set() ? '' : '<p class="ok">Passcodes haven’t been set yet. Heather sets them on the <a href="/workout4hc/setup/">setup page</a>.</p>';
wk_page($who . ' trains · sign in',
    '<h1>' . h($who) . ' trains</h1><p class="mute">Sign in once on this phone and it stays signed in.</p>' . $setup
  . ($err ? '<p class="err" role="alert">' . h($err) . '</p>' : '')
  . '<form method="post" action="./"><label for="pc">Passcode</label>'
  . '<input id="pc" name="passcode" type="password" autocomplete="current-password" required autofocus>'
  . '<button type="submit">Sign in</button></form>');
