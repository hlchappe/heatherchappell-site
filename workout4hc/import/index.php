<?php
/* Heather only. Bring in a workout history export (same shape as workout-history-2026-12-23-v2.json) and the
   exercise pictures (thumbs.zip). Merging is by id with last write wins, so importing the same file twice changes nothing. */
require_once __DIR__ . '/../_lib/common.php';
wk_noindex();
if (wk_person('hc') !== 'H') {
    wk_page('Import', '<h1>Import</h1><p>Sign in to <a href="/workout4hc/">your app</a> first, then come back to this page.</p>');
}
$db = wk_db();
$msg = '';

function wk_ms(string $iso): int {
    try { return (int)(new DateTimeImmutable($iso))->format('Uv'); } catch (Throwable $e) { return 0; }
}

function wk_import_history(PDO $db, array $j): array {
    $res = [];
    foreach (['H', 'E'] as $p) foreach (['ticks', 'days', 'settings'] as $c) $res[$p][$c] = ['added' => 0, 'updated' => 0, 'unchanged' => 0];
    $db->beginTransaction();
    foreach (['heather' => 'H', 'edwin' => 'E'] as $app => $owner) {
        foreach (['ticks', 'days', 'settings'] as $c) {
            foreach (($j['apps'][$app][$c] ?? []) as $d) {
                $id = (string)($d['id'] ?? '');
                $data = $d['data'] ?? null;
                if (!wk_valid_id($id) || !is_array($data)) continue;
                $p = $c === 'settings' ? $owner : (($data['p'] ?? '') === 'E' ? 'E' : (($data['p'] ?? '') === 'H' ? 'H' : $owner));
                $u = wk_ms((string)($d['updatedAt'] ?? '')) ?: (int)($data['t'] ?? 0) ?: 1;
                $res[$p][$c][wk_put($db, $p, $c, $id, $data, $u, false)]++;
            }
        }
    }
    $db->commit();
    return $res;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    if (!wk_csrf_ok()) $msg = '<p class="err">The page was open too long. Reload it and try again.</p>';
    elseif (($_POST['what'] ?? '') === 'history') {
        $f = $_FILES['file']['tmp_name'] ?? '';
        $j = $f && is_uploaded_file($f) ? json_decode((string)file_get_contents($f), true) : null;
        if (!is_array($j) || !isset($j['apps']) || !is_array($j['apps'])) {
            $msg = '<p class="err">That file isn’t a workout history export (it needs an “apps” section).</p>';
        } else {
            $r = wk_import_history($db, $j);
            $rows = '';
            foreach ($r as $p => $cs) foreach ($cs as $c => $n)
                $rows .= '<tr><td>' . ($p === 'H' ? 'Heather' : 'Edwin') . '</td><td>' . $c . '</td><td>' . $n['added'] . '</td><td>' . $n['updated'] . '</td><td>' . $n['unchanged'] . '</td></tr>';
            $msg = '<p class="ok">History imported.</p><table><tr><th>Who</th><th>What</th><th>New</th><th>Newer</th><th>Already here</th></tr>' . $rows . '</table>';
        }
    } elseif (($_POST['what'] ?? '') === 'thumbs') {
        $f = $_FILES['file']['tmp_name'] ?? '';
        $ok = 0; $skip = 0;
        if ($f && is_uploaded_file($f) && class_exists('ZipArchive')) {
            $zip = new ZipArchive();
            if ($zip->open($f) === true) {
                $names = wk_thumb_names();
                $dir = wk_data_dir() . '/thumbs/';
                for ($i = 0; $i < $zip->numFiles; $i++) {
                    $n = basename((string)$zip->getNameIndex($i));
                    if (!isset($names[$n])) { $skip++; continue; }
                    $bytes = $zip->getFromIndex($i);
                    if ($bytes === false || strlen($bytes) > 2 * 1024 * 1024 || substr($bytes, 0, 3) !== "\xFF\xD8\xFF") { $skip++; continue; }
                    file_put_contents($dir . $n, $bytes);
                    @chmod($dir . $n, 0600);
                    $ok++;
                }
                $zip->close();
            }
        }
        $msg = $ok ? '<p class="ok">' . $ok . ' pictures saved on the server' . ($skip ? ' (' . $skip . ' other files skipped)' : '') . '.</p>'
                   : '<p class="err">No pictures found in that file. Upload thumbs.zip.</p>';
    }
}

$st = $db->query("SELECT person, coll, COUNT(*) n FROM docs WHERE deleted = 0 GROUP BY person, coll");
$have = [];
foreach ($st as $r) $have[$r['person']][$r['coll']] = $r['n'];
$line = fn($p) => ($p === 'H' ? 'Heather' : 'Edwin') . ': ' . (int)($have[$p]['ticks'] ?? 0) . ' holds logged, ' . (int)($have[$p]['days'] ?? 0) . ' day notes';
$thumbs = count(glob(wk_data_dir() . '/thumbs/*.jpg') ?: []);
$need = count(wk_thumb_names());
$backs = glob(wk_data_dir() . '/backups/workout-*.sqlite') ?: [];
$csrf = wk_csrf();

wk_page('Import',
    '<h1>Import</h1><p><a href="/workout4hc/">‹ Back to the app</a></p>' . $msg
  . '<section><h2>On the server now</h2><p>' . h($line('H')) . '<br>' . h($line('E')) . '<br>Exercise pictures: ' . $thumbs . ' of ' . $need
  . '<br>Daily safety copies: ' . count($backs) . ' (last 30 kept)</p></section>'
  . '<section><h2>Workout history</h2><p class="mute">Upload a history export (a .json file in the same format as workout-history-2026-12-23-v2.json). Only new or newer entries are added, so uploading the same file again changes nothing.</p>'
  . '<form method="post" enctype="multipart/form-data"><input type="hidden" name="what" value="history"><input type="hidden" name="csrf" value="' . h($csrf) . '">'
  . '<input type="file" name="file" accept=".json,application/json" required><button type="submit">Import history</button></form></section>'
  . '<section><h2>Exercise pictures</h2><p class="mute">Upload thumbs.zip. The pictures stay on the server, outside the website, and only show to someone signed in.</p>'
  . '<form method="post" enctype="multipart/form-data"><input type="hidden" name="what" value="thumbs"><input type="hidden" name="csrf" value="' . h($csrf) . '">'
  . '<input type="file" name="file" accept=".zip,application/zip" required><button type="submit">Upload pictures</button></form></section>');
