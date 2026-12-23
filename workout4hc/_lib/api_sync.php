<?php
/* GET  api/sync.php?since=<rev>          -> this person's documents changed since <rev>
   POST api/sync.php {since, docs:[{coll,id,data,u,deleted}]}  -> writes the outbox, then the same as GET.
   Every query is filtered by the signed-in person, so Heather's and Edwin's data never mix. */
require_once __DIR__ . '/common.php';
wk_noindex();
$person = wk_person($APP);
if (!$person) wk_json(['error' => 'signed_out'], 401);
$db = wk_db();
$since = (int)($_GET['since'] ?? 0);
$written = 0;

if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    $raw = file_get_contents('php://input');
    if (strlen((string)$raw) > 4 * 1024 * 1024) wk_json(['error' => 'too_big'], 413);
    $in = json_decode((string)$raw, true);
    if (!is_array($in)) wk_json(['error' => 'bad_json'], 400);
    $since = (int)($in['since'] ?? $since);
    $docs = $in['docs'] ?? [];
    if (!is_array($docs) || count($docs) > 2000) wk_json(['error' => 'bad_docs'], 400);
    $db->beginTransaction();
    try {
        foreach ($docs as $d) {
            $coll = (string)($d['coll'] ?? '');
            $id = (string)($d['id'] ?? '');
            if (!in_array($coll, WK_COLLS, true) || !wk_valid_id($id)) continue;
            $del = !empty($d['deleted']);
            $data = $d['data'] ?? null;
            if (!$del && !is_array($data)) continue;
            if (!$del && strlen(json_encode($data)) > 65536) continue;
            $u = (int)($d['u'] ?? 0);
            if ($u <= 0) $u = (int)(microtime(true) * 1000);
            if (wk_put($db, $person, $coll, $id, $data, $u, $del) !== 'unchanged') $written++;
        }
        $db->commit();
    } catch (Throwable $e) {
        $db->rollBack();
        wk_json(['error' => 'write_failed'], 500);
    }
}

$st = $db->prepare('SELECT coll, id, data, updated_at, deleted, rev FROM docs WHERE person = ? AND rev > ? ORDER BY rev LIMIT 5000');
$st->execute([$person, $since]);
$out = [];
$rev = $since;
foreach ($st as $r) {
    $out[] = ['coll' => $r['coll'], 'id' => $r['id'], 'data' => $r['data'] === null ? null : json_decode($r['data'], true),
              'u' => (int)$r['updated_at'], 'deleted' => (bool)$r['deleted']];
    $rev = max($rev, (int)$r['rev']);
}
wk_json(['rev' => $rev, 'more' => count($out) >= 5000, 'written' => $written, 'docs' => $out, 'person' => $person]);
