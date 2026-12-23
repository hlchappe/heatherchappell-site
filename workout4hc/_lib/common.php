<?php
/* Workout apps backend: shared code for /workout4hc (Heather, person H) and /workout4eg (Edwin, person E).
   All data lives OUTSIDE the web folder and the git checkout, in ~/workout-data/ (or $WORKOUT_DATA):
     workout.sqlite   every saved document, both people, kept apart by the person column
     thumbs/          the exercise pictures (uploaded on the import page; never in the repo)
     backups/         a copy of workout.sqlite from the first request each day, last 30 kept
     setup-code.txt   the one-time code for the passcode setup page (only while setup is open)
   No passcode, key or log is ever written inside the repo. */

declare(strict_types=1);

const WK_APPS = ['hc' => 'H', 'eg' => 'E'];
const WK_COLLS = ['ticks', 'days', 'settings', 'prefs'];
const WK_COOKIE_DAYS = 400;

function wk_noindex(): void {
    header('X-Robots-Tag: noindex, nofollow');
    header('Referrer-Policy: same-origin');
    header('X-Content-Type-Options: nosniff');
}

function wk_data_dir(): string {
    $d = getenv('WORKOUT_DATA');
    if (!$d) {
        $root = realpath($_SERVER['DOCUMENT_ROOT'] ?? '') ?: dirname(__DIR__, 2);
        $d = dirname($root) . '/workout-data';
    }
    if (!is_dir($d)) @mkdir($d, 0700, true);
    foreach (['thumbs', 'backups'] as $s) if (!is_dir("$d/$s")) @mkdir("$d/$s", 0700, true);
    return $d;
}

function wk_db(): PDO {
    static $db = null;
    if ($db) return $db;
    $db = new PDO('sqlite:' . wk_data_dir() . '/workout.sqlite');
    $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    $db->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
    $db->exec('PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000; PRAGMA foreign_keys=ON');
    $db->exec('CREATE TABLE IF NOT EXISTS docs(person TEXT NOT NULL, coll TEXT NOT NULL, id TEXT NOT NULL, data TEXT, updated_at INTEGER NOT NULL, deleted INTEGER NOT NULL DEFAULT 0, rev INTEGER NOT NULL, PRIMARY KEY(person, coll, id))');
    $db->exec('CREATE INDEX IF NOT EXISTS docs_rev ON docs(person, rev)');
    $db->exec('CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)');
    $db->exec('CREATE TABLE IF NOT EXISTS accounts(person TEXT PRIMARY KEY, hash TEXT NOT NULL, set_at INTEGER NOT NULL)');
    $db->exec('CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, person TEXT NOT NULL, created INTEGER NOT NULL, seen INTEGER NOT NULL)');
    $db->exec('CREATE TABLE IF NOT EXISTS attempts(ip TEXT NOT NULL, t INTEGER NOT NULL)');
    wk_daily_backup($db);
    return $db;
}

/* First request each day: copy the database to backups/, keep the last 30. */
function wk_daily_backup(PDO $db): void {
    $dir = wk_data_dir() . '/backups';
    $f = $dir . '/workout-' . gmdate('Y-m-d') . '.sqlite';
    if (is_file($f)) return;
    try {
        $db->exec('VACUUM INTO ' . $db->quote($f));
        @chmod($f, 0600);
        $all = glob($dir . '/workout-*.sqlite') ?: [];
        sort($all);
        while (count($all) > 30) @unlink(array_shift($all));
    } catch (Throwable $e) { /* a missed backup never blocks the app */ }
}

function wk_secret(): string {
    $db = wk_db();
    $s = $db->query("SELECT v FROM meta WHERE k='secret'")->fetchColumn();
    if (!$s) { $s = bin2hex(random_bytes(32)); $db->prepare("INSERT OR REPLACE INTO meta(k,v) VALUES('secret',?)")->execute([$s]); }
    return $s;
}

function wk_next_rev(PDO $db): int {
    $db->exec("INSERT OR IGNORE INTO meta(k,v) VALUES('rev','0')");
    $db->exec("UPDATE meta SET v = CAST(v AS INTEGER) + 1 WHERE k='rev'");
    return (int)$db->query("SELECT v FROM meta WHERE k='rev'")->fetchColumn();
}

function wk_ip(): string { return $_SERVER['REMOTE_ADDR'] ?? '?'; }

/* At most 10 wrong tries per 15 minutes per address. */
function wk_rate_ok(): bool {
    $db = wk_db();
    $db->prepare('DELETE FROM attempts WHERE t < ?')->execute([time() - 900]);
    $st = $db->prepare('SELECT COUNT(*) FROM attempts WHERE ip = ?');
    $st->execute([wk_ip()]);
    return (int)$st->fetchColumn() < 10;
}
function wk_rate_fail(): void { wk_db()->prepare('INSERT INTO attempts(ip,t) VALUES(?,?)')->execute([wk_ip(), time()]); }

function wk_cookie_name(string $app): string { return 'wk_' . $app; }

function wk_person(string $app): ?string {
    $tok = $_COOKIE[wk_cookie_name($app)] ?? '';
    if (!is_string($tok) || strlen($tok) < 20) return null;
    $db = wk_db();
    $h = hash_hmac('sha256', $tok, wk_secret());
    $st = $db->prepare('SELECT person, seen FROM sessions WHERE token_hash = ?');
    $st->execute([$h]);
    $r = $st->fetch();
    if (!$r || $r['person'] !== WK_APPS[$app]) return null;
    if ($r['seen'] < time() - 86400) $db->prepare('UPDATE sessions SET seen = ? WHERE token_hash = ?')->execute([time(), $h]);
    return $r['person'];
}

function wk_sign_in(string $app): void {
    $tok = bin2hex(random_bytes(24));
    $db = wk_db();
    $db->prepare('INSERT INTO sessions(token_hash, person, created, seen) VALUES(?,?,?,?)')
       ->execute([hash_hmac('sha256', $tok, wk_secret()), WK_APPS[$app], time(), time()]);
    setcookie(wk_cookie_name($app), $tok, [
        'expires' => time() + WK_COOKIE_DAYS * 86400, 'path' => '/workout4' . $app . '/',
        'secure' => true, 'httponly' => true, 'samesite' => 'Lax',
    ]);
}

function wk_sign_out(string $app): void {
    $tok = $_COOKIE[wk_cookie_name($app)] ?? '';
    if (is_string($tok) && $tok !== '') wk_db()->prepare('DELETE FROM sessions WHERE token_hash = ?')->execute([hash_hmac('sha256', $tok, wk_secret())]);
    setcookie(wk_cookie_name($app), '', ['expires' => time() - 3600, 'path' => '/workout4' . $app . '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
}

function wk_check_passcode(string $person, string $pass): bool {
    $st = wk_db()->prepare('SELECT hash FROM accounts WHERE person = ?');
    $st->execute([$person]);
    $h = $st->fetchColumn();
    return $h && password_verify($pass, $h);
}

function wk_accounts_set(): bool { return (int)wk_db()->query('SELECT COUNT(*) FROM accounts')->fetchColumn() >= 2; }

function wk_json($data, int $code = 200): void {
    http_response_code($code);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($data, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
    exit;
}

/* Write one document if it is newer than what is stored (last write wins on updated_at).
   Returns 'added', 'updated' or 'unchanged'. */
function wk_put(PDO $db, string $person, string $coll, string $id, $data, int $u, bool $deleted): string {
    $st = $db->prepare('SELECT data, updated_at, deleted FROM docs WHERE person=? AND coll=? AND id=?');
    $st->execute([$person, $coll, $id]);
    $cur = $st->fetch();
    $json = $deleted ? null : json_encode($data, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
    if ($cur) {
        if ($cur['updated_at'] > $u) return 'unchanged';
        if ($cur['updated_at'] == $u && $cur['data'] === $json && (int)$cur['deleted'] === (int)$deleted) return 'unchanged';
    }
    $db->prepare('INSERT OR REPLACE INTO docs(person, coll, id, data, updated_at, deleted, rev) VALUES(?,?,?,?,?,?,?)')
       ->execute([$person, $coll, $id, $json, $u, $deleted ? 1 : 0, wk_next_rev($db)]);
    return $cur ? 'updated' : 'added';
}

function wk_valid_id(string $id): bool { return (bool)preg_match('/^[A-Za-z0-9_.:-]{1,80}$/', $id); }

/* The exercise ids from ex.json: the only names the picture endpoint will serve. */
function wk_thumb_names(): array {
    $ex = json_decode((string)@file_get_contents(dirname(__DIR__) . '/data/ex.json'), true) ?: [];
    $out = [];
    foreach ($ex as $e) if (!empty($e['thumb'])) $out[basename($e['thumb'])] = true;
    return $out;
}

function wk_page(string $title, string $body): void {
    header('Content-Type: text/html; charset=utf-8');
    header('Cache-Control: no-store');
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
       . '<meta name="robots" content="noindex, nofollow"><title>' . htmlspecialchars($title) . '</title>'
       . '<style>:root{color-scheme:light dark}body{font:17px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;margin:0;padding:24px 18px 60px;max-width:520px;margin-inline:auto;background:light-dark(#f6f4ef,#151515);color:light-dark(#17191c,#eee)}'
       . 'h1{font-size:26px;margin:8px 0 6px}p{margin:0 0 14px}label{display:block;font-weight:700;margin:16px 0 6px}input[type=password],input[type=text]{width:100%;box-sizing:border-box;font-size:18px;padding:12px;border-radius:10px;border:1px solid light-dark(#bbb,#555);background:light-dark(#fff,#222);color:inherit}'
       . 'input[type=file]{font-size:16px;margin:6px 0}button{margin-top:18px;font:700 17px system-ui,sans-serif;padding:13px 20px;border-radius:12px;border:0;background:light-dark(#17191c,#eee);color:light-dark(#fff,#111);min-height:48px;width:100%}'
       . '.err{background:light-dark(#fde2e2,#4a1f1f);padding:10px 12px;border-radius:10px}.ok{background:light-dark(#dff3df,#1f3a22);padding:10px 12px;border-radius:10px}.mute{color:light-dark(#666,#aaa);font-size:15px}table{border-collapse:collapse;width:100%;font-size:15px}td,th{padding:6px 4px;border-bottom:1px solid light-dark(#ddd,#333);text-align:left}'
       . 'section{margin:28px 0}</style></head><body>' . $body . '</body></html>';
    exit;
}

function wk_csrf(): string {
    $t = hash_hmac('sha256', 'csrf|' . ($_COOKIE['wk_hc'] ?? '') . '|' . ($_COOKIE['wk_eg'] ?? '') . '|' . gmdate('Y-m-d'), wk_secret());
    return substr($t, 0, 32);
}
function wk_csrf_ok(): bool {
    $sent = (string)($_POST['csrf'] ?? '');
    return hash_equals(wk_csrf(), $sent) || hash_equals(substr(hash_hmac('sha256', 'csrf|' . ($_COOKIE['wk_hc'] ?? '') . '|' . ($_COOKIE['wk_eg'] ?? '') . '|' . gmdate('Y-m-d', time() - 86400), wk_secret()), 0, 32), $sent);
}
function h($s): string { return htmlspecialchars((string)$s, ENT_QUOTES); }
