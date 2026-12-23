<?php
/* One-time passcode setup for both apps.
   It only works with the one-time code kept on the server in ~/workout-data/setup-code.txt (never in the repo).
   The first visit before any passcode exists creates that file; Heather reads it on the server, types it here,
   sets both passcodes, and the file is deleted, which locks this page.
   To change a passcode later: put any code of your choice in ~/workout-data/setup-code.txt, then come back here. */
require_once __DIR__ . '/../_lib/common.php';
wk_noindex();
$file = wk_data_dir() . '/setup-code.txt';
$read = fn() => is_file($file) ? strtoupper(preg_replace('/[^A-Za-z0-9]/', '', (string)file_get_contents($file))) : '';

if ($read() === '' && !wk_accounts_set()) {
    $abc = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
    $c = '';
    for ($i = 0; $i < 16; $i++) $c .= $abc[random_int(0, strlen($abc) - 1)] . (($i % 4 === 3 && $i < 15) ? '-' : '');
    file_put_contents($file, $c . "\n");
    @chmod($file, 0600);
}
$code = $read();
if ($code === '') {
    wk_page('Setup locked', '<h1>Setup is locked</h1><p>Both passcodes are set, so this page is closed.</p>'
      . '<p class="mute">To change a passcode, put a code of your choice in the file <b>workout-data/setup-code.txt</b> in your DreamHost home folder, then reload this page.</p>'
      . '<p><a href="/workout4hc/">Open Heather’s app</a></p>');
}

$err = '';
$keep = wk_accounts_set();
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    $given = strtoupper(preg_replace('/[^A-Za-z0-9]/', '', (string)($_POST['code'] ?? '')));
    $set = [];
    foreach (['H' => 'h', 'E' => 'e'] as $p => $k) {
        $a = (string)($_POST[$k . '1'] ?? ''); $b = (string)($_POST[$k . '2'] ?? '');
        if ($a === '' && $b === '' && $keep) continue;
        if ($a !== $b) { $err = ($p === 'H' ? 'Heather’s' : 'Edwin’s') . ' two passcodes don’t match.'; break; }
        if (mb_strlen($a) < 6) { $err = 'Each passcode needs at least 6 characters.'; break; }
        $set[$p] = $a;
    }
    if (!wk_rate_ok()) $err = 'Too many tries. Wait 15 minutes and try again.';
    elseif (!$err && !hash_equals($code, $given)) { wk_rate_fail(); $err = 'That one-time code didn’t match the one on the server.'; }
    elseif (!$err && !$set) $err = 'Type at least one new passcode.';
    if (!$err) {
        $db = wk_db();
        foreach ($set as $p => $pass) {
            $db->prepare('INSERT OR REPLACE INTO accounts(person, hash, set_at) VALUES(?,?,?)')->execute([$p, password_hash($pass, PASSWORD_DEFAULT), time()]);
            $db->prepare('DELETE FROM sessions WHERE person = ?')->execute([$p]);
        }
        @unlink($file);
        wk_page('Passcodes set', '<h1>Passcodes set</h1><p class="ok">Done. The one-time code is deleted and this page is locked.</p>'
          . '<p><a href="/workout4hc/">Open Heather’s app</a> · <a href="/workout4eg/">Open Edwin’s app</a></p>'
          . '<p class="mute">Next: sign in to your app, then open the <a href="/workout4hc/import/">import page</a> to bring in your history and the exercise pictures.</p>');
    }
}

$opt = $keep ? ' <span class="mute">(leave blank to keep the current one)</span>' : '';
wk_page('Set the passcodes',
    '<h1>Set the passcodes</h1>'
  . '<p class="mute">Type the one-time code from the file <b>workout-data/setup-code.txt</b> in your DreamHost home folder (outside the website folder). It works once, then this page locks.</p>'
  . ($err ? '<p class="err" role="alert">' . h($err) . '</p>' : '')
  . '<form method="post" action="./" autocomplete="off">'
  . '<label for="code">One-time code</label><input id="code" name="code" type="text" autocapitalize="characters" spellcheck="false" required>'
  . '<label for="h1">Heather’s passcode' . $opt . '</label><input id="h1" name="h1" type="password" autocomplete="new-password">'
  . '<label for="h2">Heather’s passcode again</label><input id="h2" name="h2" type="password" autocomplete="new-password">'
  . '<label for="e1">Edwin’s passcode' . $opt . '</label><input id="e1" name="e1" type="password" autocomplete="new-password">'
  . '<label for="e2">Edwin’s passcode again</label><input id="e2" name="e2" type="password" autocomplete="new-password">'
  . '<button type="submit">Set passcodes</button></form>');
