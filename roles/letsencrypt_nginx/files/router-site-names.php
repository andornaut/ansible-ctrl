<?php
// Keeps one pfSense DNS Resolver host override matched to a web server's site names.
//
//     php router-site-names.php [--dry-run] <address> <name>...
//
// Only names directly under the router's own domain are managed. The override is found by its
// description, so every other override is left alone. Prints one line per change, nothing when
// there is none.

require_once("config.inc");

const DESCRIPTION = "nginx vhosts";
const LOADED = "/var/unbound/host_entries.conf";
const RELOAD = "timeout 120 /usr/local/sbin/pfSsh.php playback svc restart unbound >/dev/null 2>&1";

function fail(string $message): never {
	fwrite(STDERR, $message . "\n");
	exit(1);
}

function aliases(array $override): array {
	$items = is_array($override["aliases"] ?? null) ? ($override["aliases"]["item"] ?? []) : [];
	return is_array($items) ? $items : [];
}

function fqdn(array $entry): string {
	return strtolower($entry["host"] . "." . $entry["domain"]);
}

function names(array $override): array {
	return array_map("fqdn", [$override, ...aliases($override)]);
}

// The names the resolver's generated file gives this address.
function loaded(string $address): array {
	$pattern = '/^local-data: "(\S+?)\.? A ' . preg_quote($address, "/") . '"/m';
	preg_match_all($pattern, (string) @file_get_contents(LOADED), $matches);
	return $matches[1];
}

$args = array_slice($argv, 1);
$dry_run = ($args[0] ?? "") === "--dry-run";
if ($dry_run) {
	array_shift($args);
}
$address = array_shift($args) ?? "";
filter_var($address, FILTER_VALIDATE_IP, FILTER_FLAG_IPV4) || fail("Not an IPv4 address: $address");

$domain = strtolower(config_get_path("system/domain", ""));
$pattern = '/^[a-z0-9]([a-z0-9-]*[a-z0-9])?\.' . preg_quote($domain, "/") . '$/';
$wanted = array_values(array_unique(preg_grep($pattern, array_map("strtolower", $args))));
sort($wanted);
$wanted || fail("No site is directly under this router's domain, $domain");

$overrides = config_get_path("unbound/hosts", []);
$overrides = is_array($overrides) ? $overrides : [];
$managed = null;
$taken = [strtolower(config_get_path("system/hostname", "") . ".$domain") => "the router"];
foreach ($overrides as $index => $override) {
	if (($override["descr"] ?? "") === DESCRIPTION) {
		$managed === null || fail("More than one host override is described as " . DESCRIPTION);
		$managed = $index;
		continue;
	}
	foreach (names($override) as $name) {
		$taken[$name] = "another host override";
	}
}
foreach (config_get_path("dhcpd", []) as $interface) {
	foreach (is_array($interface) ? ($interface["staticmap"] ?? []) : [] as $lease) {
		if (!empty($lease["hostname"])) {
			$zone = ($lease["domain"] ?? "") ?: (($interface["domain"] ?? "") ?: $domain);
			$taken[strtolower($lease["hostname"] . ".$zone")] = "a DHCP reservation";
		}
	}
}
foreach ($wanted as $name) {
	isset($taken[$name]) && fail("$name already belongs to {$taken[$name]}");
}

$current = $managed === null ? [] : names($overrides[$managed]);
$added = array_diff($wanted, $current);
$removed = array_diff($current, $wanted);
$moved = $managed !== null && $overrides[$managed]["ip"] !== $address;
$changes = [
	...array_map(fn($name) => "add $name", $added),
	...array_map(fn($name) => "remove $name", $removed),
	...($moved ? ["address $address"] : []),
];

if ($changes && !$dry_run) {
	$entries = array_map(fn($name) => ["host" => explode(".", $name)[0], "domain" => $domain], $wanted);
	$items = array_map(fn($entry) => [...$entry, "description" => ""], array_slice($entries, 1));
	$override = [
		...$entries[0],
		"ip" => $address,
		"descr" => DESCRIPTION,
		"aliases" => $items ? ["item" => $items] : "",
	];
	if ($managed === null) {
		$overrides[] = $override;
	} else {
		$overrides[$managed] = $override;
	}
	config_set_path("unbound/hosts", $overrides);
	write_config("Match " . DESCRIPTION . " to the web server: " . implode(", ", $changes));
}

// Compared with what is loaded rather than with what was saved, so a run after a failed reload
// repairs it.
$stale = fn() => array_diff($wanted, loaded($address)) || array_intersect($removed, loaded($address));
if ($stale()) {
	$changes[] = "reload the resolver";
	if (!$dry_run) {
		exec(RELOAD);
		$stale() && fail("The resolver did not load the changed names");
	}
}
echo $changes ? implode("\n", $changes) . "\n" : "";
