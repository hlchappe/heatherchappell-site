<?php
/* TEMPORARY live check (removed right after it runs): the same checks as tests/test_addresses.sh, from the server. */
header('X-Robots-Tag: noindex, nofollow'); header('Content-Type: text/plain; charset=utf-8'); header('Cache-Control: no-store');
$B = 'https://heatherchappell.com';
$list = [['/workout4hc',200,1],['/workout4hc/',200,1],['/WORKOUT4HC',200,1],['/Workout4HC/',200,1],['/workout4hc/index.php',200,1],
 ['/workout4eg',200,1],['/workout4eg/',200,1],['/WORKOUT4EG/',200,1],['/WorkOut4eg',200,1],['/workout4hc/setup/',200,1],['/WORKOUT4HC/setup/',200,1],['/workout4hc/import/',200,1],
 ['/workout4hc/api/sync.php',401,0],['/workout4eg/api/sync.php',401,0],['/workout4hc/api/thumb.php?f=SQ1.jpg',401,0],['/workout4hc/store.js',200,0],['/workout4hc/data/ex.json',200,0],
 ['/workout4hc/manifest.webmanifest',200,0],['/workout4eg/manifest.webmanifest',200,0],['/workout4hc/sw.js',200,0],['/workout4eg/sw.js',200,0],['/workout4hc/icon-512.png',200,0],['/workout4eg/apple-touch-icon.png',200,0],
 ['/workout4hc/_app.html',404,0],['/workout4eg/_app.html',404,0],['/workout4hc/_lib/common.php',404,0],['/workout4hc/_src/heather-app.html',404,0],['/workout4hc/tests/harness.js',404,0]];
function hop($url) { $ctx = stream_context_create(['http' => ['follow_location' => 0, 'ignore_errors' => true, 'timeout' => 15, 'header' => "User-Agent: wk-check\r\n"]]);
  $body = @file_get_contents($url, false, $ctx); $h = $http_response_header ?? []; $code = 0; $loc = null; $rob = 0; $ct='';
  foreach ($h as $l) { if (preg_match('#^HTTP/\S+ (\d+)#', $l, $m)) $code = (int)$m[1]; if (stripos($l, 'location:') === 0) $loc = trim(substr($l, 9)); if (preg_match('/^x-robots-tag:\s*noindex,\s*nofollow/i', $l)) $rob++; if (stripos($l,'content-type:')===0) $ct=trim(substr($l,13)); }
  return [$code, $loc, $rob, (string)$body, $ct]; }
$pass = 0; $n = 0;
foreach ($list as [$p, $want, $html]) {
  $url = $B . $p; $hops = []; $final = null;
  for ($i = 0; $i < 5; $i++) { [$c, $loc, $rob, $body, $ct] = hop($url); $hops[] = "$c" . ($rob ? '+robots' : '-NOROBOTS'); $final = [$c, $rob, $body, $ct, $url];
    if ($c >= 300 && $c < 400 && $loc) { $url = str_starts_with($loc, 'http') ? $loc : $B . $loc; continue; } break; }
  $allRob = !in_array(false, array_map(fn($x) => str_contains($x, '+robots'), $hops), true);
  $meta = str_contains($final[2], '<meta name="robots" content="noindex, nofollow">');
  $ok = $final[0] == $want && ($want == 404 || $allRob) && (!$html || $meta);
  $n++; if ($ok) $pass++;
  printf("%s %s -> %s (hops: %s%s) %s\n", $ok ? 'PASS' : 'FAIL', $p, $final[0], implode(' > ', $hops), $html ? ($meta ? ', meta tag' : ', NO META') : '', substr($final[4], strlen($B)));
}
foreach (['/sitemap.xml', '/robots.txt', '/llms.txt', '/llms-full.txt', '/'] as $p) { $n++; $b = (string)@file_get_contents($B . $p); $hit = stripos($b, 'workout4') !== false; if (!$hit) $pass++; printf("%s %s %s\n", $hit ? 'FAIL' : 'PASS', $p, $hit ? 'MENTIONS an address' : 'does not mention either address'); }
echo "$pass of $n checks passed\n";
