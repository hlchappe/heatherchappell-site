<?php
header('X-Robots-Tag: noindex, nofollow'); header('Content-Type: text/plain'); header('Cache-Control: no-store');
$o = [];
$o['php'] = PHP_VERSION;
$o['sapi'] = PHP_SAPI;
$o['pdo_sqlite'] = extension_loaded('pdo_sqlite') ? 'yes' : 'no';
if ($o['pdo_sqlite']==='yes') { try { $db=new PDO('sqlite::memory:'); $o['sqlite']=$db->query('select sqlite_version()')->fetchColumn(); $db->exec("create table t(a)"); $db->exec("insert into t values(json('{\"x\":1}'))"); $o['sqlite_json']='yes'; } catch (Throwable $e) { $o['sqlite_err']=get_class($e); } }
$o['password_hash'] = function_exists('password_hash') ? 'yes' : 'no';
$o['random_bytes'] = function_exists('random_bytes') ? 'yes' : 'no';
$o['zip'] = class_exists('ZipArchive') ? 'yes' : 'no';
$doc = realpath($_SERVER['DOCUMENT_ROOT'] ?? '');
$here = realpath(__DIR__);
$repo = dirname($here);
$o['docroot_is_repo_root'] = ($doc === $repo) ? 'yes' : 'no';
$o['repo_has_git'] = is_dir($repo.'/.git') ? 'yes' : 'no';
$home = getenv('HOME') ?: (function_exists('posix_getpwuid') ? posix_getpwuid(posix_geteuid())['dir'] : '');
$o['home_known'] = $home ? 'yes' : 'no';
$o['home_outside_docroot'] = ($home && $doc && strpos($doc.'/', rtrim(realpath($home),'/').'/')===0 && realpath($home)!==$doc) ? 'yes (docroot is inside home)' : 'check';
$t = $home.'/.wk-probe-'.bin2hex(random_bytes(3));
$o['home_writable'] = (@mkdir($t, 0700) && @file_put_contents("$t/x",'1') && @unlink("$t/x") && @rmdir($t)) ? 'yes' : 'no';
$o['docroot_depth_under_home'] = ($home && $doc) ? substr_count(substr($doc, strlen(rtrim(realpath($home),'/'))), '/') : '?';
$o['session'] = function_exists('session_start') ? 'yes' : 'no';
$o['https'] = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS']!=='off') ? 'yes' : 'no';
$o['upload_max'] = ini_get('upload_max_filesize'); $o['post_max']=ini_get('post_max_size');
$o['allow_url_fopen'] = ini_get('allow_url_fopen');
$o['date_tz'] = date_default_timezone_get();
foreach ($o as $k=>$v) echo "$k: $v\n";
