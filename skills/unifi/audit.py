"""Read-only UniFi audit through the documented cloud API. Usage: audit.py [--live]

Sends GET requests only and prints findings, never raw API data.
--live adds four WiFi measurements, 15 seconds apart.
"""
import ipaddress
import json
import os
import re
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import quote, urlencode

API = "https://api.ui.com"
CLOUD_STATUS = "https://status.ui.com/api/v2/status.json"
# Practical limits, not standards.
RETRY_PCT = 20          # WiFi frames sent again
LOSS_PCT = 2            # packet loss that counts, in one 5-minute period
BAD_PERIODS = 0.05      # share of bad periods before the ISP is reported
LATENCY_MS = 100
BACKUP_DAYS = 8         # UniFi makes one a week
SAME_CAUSE_SECONDS = 60
MAX_FIXES = 5
DOWN = {"OFFLINE", "CONNECTION_INTERRUPTED", "ISOLATED"}
COMMON_LANS = [ipaddress.ip_network(n) for n in ("192.168.0.0/24", "192.168.1.0/24", "10.0.0.0/24")]

# Public DNS services that left a country after a court order, by ISO 3166 number, as in reportedState.country.
# shortcut: a fixed list checked in December 2026, update it when a service leaves or returns.
COUNTRIES = {56: "Belgium", 250: "France", 620: "Portugal"}
DNS_LEFT = [
    ("Quad9", {"9.9.9.9", "9.9.9.10", "9.9.9.11", "149.112.112.112", "149.112.112.10", "149.112.112.11"}, {250: "2026-11-24"}),
    ("OpenDNS", {"208.67.222.222", "208.67.220.220", "208.67.222.123", "208.67.220.123"},
     {56: "2026-12-17", 250: "2024-06-28", 620: "2024-06-28"}),
    ("Cloudflare", {"1.1.1.1", "1.0.0.1"}, {56: "2027-01-02"}),
]


class ApiError(Exception):
    pass


def get(path, **query):
    url = API + path + ("?" + urlencode(query) if query else "")
    key = re.sub(r"\s", "", os.environ.get("UNIFI_API_KEY") or "placeholder")
    for attempt in range(2):
        run = subprocess.run(["curl", "-q", "-sS", "-m", "30", "-H", "@-", "-w", "\n%{http_code}", url],
                             input=f"X-API-Key: {key}\n", capture_output=True, text=True, encoding="utf-8")
        body, _, status = run.stdout.rpartition("\n")
        if status == "429" and attempt == 0:
            wait = re.search(r"retry after ([\d.]+)s", body)
            time.sleep(min(float(wait[1]) if wait else 5, 30))
            continue
        if status != "200":
            raise ApiError("no connection" if status in ("", "000") else status)
        try:
            return json.loads(body)
        except ValueError:
            raise ApiError("unreadable answer") from None


def by_token(path, **query):
    items = []
    while True:
        page = get(path, **query)
        items += page.get("data") or []
        if not page.get("nextToken"):
            return items
        query["nextToken"] = page["nextToken"]


def by_offset(path):
    items = []
    while True:
        page = get(path, limit=200, offset=len(items))
        items += page.get("data") or []
        if not page.get("data") or len(items) >= page.get("totalCount", 0):
            return items


def clean(text):
    """Names are written by others: keep them on one short line."""
    return " ".join(str(text or "unnamed").split())[:60]


def names(items):
    return ", ".join(clean(i.get("name")) for i in items)


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def private(text):
    try:
        return not ipaddress.ip_address(text).is_global
    except ValueError:
        return False


def radios(device, band):
    return [r for r in (device.get("interfaces") or {}).get("radios") or [] if r.get("frequencyGHz") == band]


def airtime(channel, width):
    """The 20 MHz channels used by a 5 GHz radio."""
    base = 36 if channel <= 64 else 100 if channel <= 144 else 149
    size = max(width // 20, 1)
    first = (channel - base) // 4 // size * size
    return {base + 4 * (first + i) for i in range(size)}


# Each check takes the collected data and returns a list of (level, text), with level fix, optional or good.
# A check that lacks its data raises KeyError and is reported as not checked.

def check_offline(d):
    down = [x for x in d["devices"] if x.get("state") in DOWN]
    if not down:
        return [("good", f"All {len(d['devices'])} UniFi devices are online.")]
    seen = sorted((when(t), x["name"], x) for x in down if (t := (d["stats"].get(x["id"]) or {}).get("lastHeartbeatAt")))
    found, group = [], []
    for item in seen + [None]:
        if group and (item is None or (item[0] - group[-1][0]).total_seconds() > SAME_CAUSE_SECONDS):
            text = f"Offline since {group[0][0]:%Y-%m-%d %H:%M} UTC: {names(x for _, _, x in group)}."
            if len(group) > 1:
                text += " They were lost together, so look for one cause: power, a switch, or switched off on purpose."
            found.append(("fix", text))
            group = []
        if item:
            group.append(item)
    never = [x for x in down if not (d["stats"].get(x["id"]) or {}).get("lastHeartbeatAt")]
    if never:
        found.append(("fix", f"No recent contact with {names(never)}. Check cable and PoE, or remove it if it is gone."))
    return found


def check_dns(d):
    found = []
    for net in d["networks"]:
        ip = net.get("ipv4Configuration") or {}
        servers = [s for s in (ip.get("dhcpConfiguration") or {}).get("dnsServerIpAddressesOverride") or [] if s]
        country = d["host"].get("country")
        for service, addresses, left in DNS_LEFT:
            if country in left and addresses & set(servers):
                verb = "stopped" if f"{d['now']:%Y-%m-%d}" >= left[country] else "will stop"
                found.append(("fix", f"{clean(net['name'])} uses the DNS of {service}, which {verb} serving {COUNTRIES[country]} on "
                                     f"{left[country]}. Websites then fail to open although the line works. Choose another DNS server."))
        if len(servers) != 1 or not private(servers[0]) or servers[0] == ip.get("hostIpAddress"):
            continue
        lan = ipaddress.ip_network(f"{ip['hostIpAddress']}/{ip['prefixLength']}", strict=False)
        if ipaddress.ip_address(servers[0]) in lan and servers[0] not in {c.get("ipAddress") for c in d["clients"]}:
            found.append(("fix", f"The only DNS server of {clean(net['name'])} ({servers[0]}) is not in the client list. "
                                 "If it is down, the internet seems down on every device."))
        else:
            found.append(("optional", f"{clean(net['name'])} relies on one local DNS server ({servers[0]}). If it stops, "
                                      "the internet seems down everywhere. A second one with the same filtering avoids this."))
    return found


def check_isp(d):
    periods = [p["data"]["wan"] for p in d["isp"] if (p.get("data") or {}).get("wan")]
    if not periods:
        raise KeyError("isp")
    # Loss with a latency of 0 is a gap in the measurement, not an outage.
    loss = [p for p in periods if (p.get("packetLoss") or 0) >= LOSS_PCT and p.get("avgLatency")]
    down = [p for p in periods if p.get("downtime")]
    latency = statistics.median([p["avgLatency"] for p in periods if p.get("avgLatency")] or [0])
    found = []
    if down:
        found.append(("fix", f"The internet connection dropped in {len(down)} of the last {len(periods)} five-minute periods."))
    if len(loss) > len(periods) * BAD_PERIODS:
        found.append(("fix", f"The internet line lost data in {len(loss)} of {len(periods)} five-minute periods: calls and "
                             "games may stutter. This is on the provider's side or its router, not the WiFi."))
    if latency > LATENCY_MS:
        found.append(("fix", f"The internet connection is slow to respond (typically {latency:.0f} ms)."))
    return found or [("good", f"The internet line was stable over the last 24 hours (typically {latency:.0f} ms).")]


def check_retries(d):
    found, measured = [], False
    for ap in d["aps"]:
        for band in (2.4, 5, 6):
            values = [r["txRetriesPct"] for s in d["samples"].get(ap["id"], []) for r in (s.get("interfaces") or {}).get("radios") or []
                      if r.get("frequencyGHz") == band and r.get("txRetriesPct") is not None]
            measured = measured or bool(values)
            if values and statistics.median(values) >= RETRY_PCT:
                span, count = f"{values[0]:.0f}%", ""
                if len(values) > 1:
                    span, count = f"{min(values):.0f} to {max(values):.0f}%", f" ({len(values)} measurements)"
                found.append(("fix", f"{clean(ap['name'])}, {band} GHz: {span} of the data is sent again{count}. WiFi there may feel slow; "
                                     "check channels and interference first."))
    if d["aps"] and not measured:
        raise KeyError("samples")
    return found or ([("good", "Access points rarely have to repeat data.")] if d["aps"] else [])


def check_5ghz(d):
    # Two access points linked by WiFi (mesh) must share a channel.
    mesh = {frozenset((a["id"], (a.get("uplink") or {}).get("deviceId"))) for a in d["aps"]}
    used = [(a, r["channel"], airtime(r["channel"], r["channelWidthMHz"])) for a in d["aps"] for r in radios(a, 5) if r.get("channel")]
    if len({a["id"] for a in d["aps"] if radios(a, 5)}) > len({a["id"] for a, _, _ in used}):
        raise KeyError("channels")
    clash = {}
    for i, (a, ca, ta) in enumerate(used):
        for b, cb, tb in used[i + 1:]:
            if ta & tb and a["id"] != b["id"] and frozenset((a["id"], b["id"])) not in mesh:
                clash[a["id"]], clash[b["id"]] = f"{clean(a['name'])} ({ca})", f"{clean(b['name'])} ({cb})"
    if clash:
        return [("fix", f"These access points talk over each other on 5 GHz: {', '.join(clash.values())}. If they are within reach of "
                        "each other, give them separate channels, for example 36, 52 and 100.")]
    return [("good", "Access points use separate 5 GHz channels.")] if len(used) > 1 else []


def check_24ghz(d):
    wide = [a for a in d["aps"] if any((r.get("channelWidthMHz") or 0) > 20 for r in radios(a, 2.4))]
    if wide:
        return [("fix", f"2.4 GHz is set too wide (40 MHz) on {names(wide)}: it picks up more interference from neighbours. "
                        "Use 20 MHz, on channels 1, 6 and 11.")]
    return [("good", "2.4 GHz uses the recommended width.")] if any(radios(a, 2.4) for a in d["aps"]) else []


def check_backup(d):
    if not d["host"].get("latestBackupTime"):
        return [("optional", "The API reports no cloud backup date. Check the backups in the UniFi settings.")]
    age = (d["now"] - when(d["host"]["latestBackupTime"])).days
    if age > BACKUP_DAYS:
        return [("fix", f"The last cloud backup is {age} days old.")]
    return [("good", "The cloud backup is recent.")]


def check_updates(d):
    apps = [f"{a['name']} {a['updateAvailable']}" for a in d["host"]["controllers"] if a.get("isInstalled") and a.get("updateAvailable")]
    waiting = [x for x in d["devices"] if x.get("firmwareUpdatable")]
    text = "; ".join(filter(None, [", ".join(map(clean, apps)), names(waiting)]))
    return [("optional", f"Updates available: {text}. Read the release notes and check the backup first.")] if text else [("good", "Everything is up to date.")]


def check_wifi(d):
    on = [w for w in d["wifi"] if w.get("enabled")]
    kind = lambda w: (w.get("securityConfiguration") or {}).get("type")
    old = [w for w in on if kind(w) == "WPA2_PERSONAL" and w.get("type") != "IOT_OPTIMIZED"]
    unprotected = [w for w in on if kind(w) == "OPEN"]
    found = []
    if unprotected:
        found.append(("optional", f"WiFi without a password: {names(unprotected)}. Fine for a guest portal, otherwise protect it."))
    if old:
        found.append(("optional", f"{names(old)} uses WPA2, which is still fine. WPA2/WPA3 is a little safer if all your devices accept it."))
    return found


def check_silent_aps(d):
    on = [w for w in d["wifi"] if w.get("enabled")]
    tags = {t["id"]: set(t.get("deviceIds") or []) for t in d["tags"]}

    def covers(wifi, ap):
        only = wifi.get("broadcastingDeviceFilter")
        return not only or ap in (only.get("deviceIds") or []) or any(ap in tags.get(t, ()) for t in only.get("deviceTagIds") or [])

    silent = [a for a in d["all_aps"] if on and not any(covers(w, a["id"]) for w in on)]
    return [("optional", f"No WiFi is assigned to {names(silent)}. Normal if it only links other devices.")] if silent else []


def check_separation(d):
    lans = [n for n in d["networks"] if n.get("enabled") and n.get("management") != "UNMANAGED"]
    if len(lans) == 1:
        return [("optional", f"All devices share one network ({clean(lans[0]['name'])}). A separate network for cameras, plugs and other "
                             "smart devices limits the damage if one is hacked.")]
    return [("good", f"{len(lans)} separate networks.")] if lans else []


def check_ips(d):
    mode = d["site"]["statistics"]["gateway"]["ipsMode"]
    if mode == "disabled":
        return [("optional", "Intrusion prevention is off. It adds protection, but can lower the top speed on small gateways.")]
    return [("good", "Intrusion prevention is on.")]


def forwards(d):
    """Allow rules from the internet to one address: (address, ports, name)."""
    zone = {z["id"]: z["name"] for z in d["zones"]}
    for p in d["policies"]:
        only = p["destination"].get("trafficFilter") or {}
        if not p.get("enabled") or p["action"]["type"] != "ALLOW" or zone.get(p["source"].get("zoneId")) != "External" or p.get("connectionStateFilter"):
            continue
        ports = [str(i.get("value") or f"{i.get('start')}-{i.get('stop')}") for i in (only.get("portFilter") or {}).get("items") or []]
        for item in (only.get("ipAddressFilter") or {}).get("items") or []:
            if item.get("type") == "IP_ADDRESS":
                yield item["value"], "/".join(ports) or "all ports", clean(p.get("name"))


def check_rules(d):
    found, present = [], {c.get("ipAddress") for c in d["clients"]}
    opened = list(forwards(d))
    if opened:
        text = "; ".join(f"{port} to {ip} ({name})" + ("" if ip in present else ", not connected now, perhaps switched off") for ip, port, name in opened)
        found.append(("optional", f"Open from the internet: {text}. Close what you no longer use."))
    else:
        found.append(("good", "No port is open to a device from the internet."))
    own = [p for p in d["policies"] if (p.get("metadata") or {}).get("origin") == "USER_DEFINED"]
    if own:
        found.append(("optional", f"{len(own)} custom firewall rules. Read them again and remove leftovers."))
    return found


def check_remote_access(d):
    vpn = [v for v in d["vpn"] if v.get("enabled")]
    found = []
    if (vpn or list(forwards(d))) and any(private(w.get("ipv4") or "") for w in d["host"]["wans"]):
        found.append(("optional", "The gateway is behind another router (double NAT). VPN and open ports work only if that router forwards them too."))
    for net in d["networks"] if vpn else []:
        ip = net.get("ipv4Configuration") or {}
        if ip and any(ipaddress.ip_address(ip["hostIpAddress"]) in lan for lan in COMMON_LANS):
            found.append(("optional", f"{clean(net['name'])} uses {ip['hostIpAddress']}/{ip['prefixLength']}, like many homes and hotels. "
                                      "The VPN can fail from a place that uses the same addresses."))
    return found


CHECKS = {
    "devices offline": check_offline, "DNS": check_dns, "internet line": check_isp, "WiFi quality": check_retries,
    "5 GHz channels": check_5ghz, "2.4 GHz channels": check_24ghz, "backup": check_backup, "updates": check_updates,
    "WiFi security": check_wifi, "access points without WiFi": check_silent_aps, "separate networks": check_separation,
    "intrusion prevention": check_ips, "open ports and rules": check_rules, "remote access": check_remote_access,
}


class Data(dict):
    """Collected sections; reading one that failed raises KeyError."""


def collect(host, site, local, base, live, pool):
    """Fetch what the checks need. A section that fails is left out."""
    data, failed = Data(site=site, now=datetime.now(timezone.utc)), {}
    state = host.get("reportedState") or {}
    data["host"] = {"latestBackupTime": host.get("latestBackupTime"), "controllers": state.get("controllers") or [], "wans": state.get("wans") or [], "country": state.get("country")}
    root = f"{base}/sites/{local['id']}"

    def isp():
        rows = by_token("/v1/isp-metrics/5m", duration="24h")
        return [p for r in rows if r.get("hostId") == host["id"] and r.get("siteId") == site.get("siteId") for p in r.get("periods") or []]

    def details(kind):
        return list(pool.map(lambda i: get(f"{root}/{kind}/{i['id']}"), by_offset(f"{root}/{kind}")))

    jobs = {"isp": isp, "clients": lambda: by_offset(f"{root}/clients"), "tags": lambda: by_offset(f"{root}/device-tags"),
            "zones": lambda: by_offset(f"{root}/firewall/zones"), "policies": lambda: by_offset(f"{root}/firewall/policies"),
            "vpn": lambda: by_offset(f"{root}/vpn/servers"), "networks": lambda: details("networks"),
            "wifi": lambda: details("wifi/broadcasts"), "devices": lambda: details("devices")}
    # A second pool: these jobs wait for work they put in the first one.
    with ThreadPoolExecutor(3) as outer:
        running = {name: outer.submit(job) for name, job in jobs.items()}
    for name, job in running.items():
        try:
            data[name] = job.result()
        except ApiError as error:
            failed[name] = str(error)
    if "devices" in data:
        data["all_aps"] = [x for x in data["devices"] if "accessPoint" in (x.get("features") or {})]
        data["aps"] = [x for x in data["all_aps"] if x.get("state") == "ONLINE"]

        def stats(device):
            try:
                return device["id"], get(f"{root}/devices/{device['id']}/statistics/latest")
            except ApiError as error:
                failed["statistics"] = str(error)
                return device["id"], None

        first = dict(pool.map(stats, data["devices"]))
        if all(first.values()):
            data["stats"] = first
        rounds = [first]
        for _ in range(3 if live else 0):
            time.sleep(15)
            rounds.append(dict(pool.map(stats, data["aps"])))
        data["samples"] = {a["id"]: [r[a["id"]] for r in rounds if r.get(a["id"])] for a in data["aps"]}
    return data, failed


def run_checks(data):
    result = {"fix": [], "optional": [], "good": [], "unchecked": []}
    for name, check in CHECKS.items():
        try:
            for level, text in check(data):
                result[level].append(text)
        except (KeyError, TypeError, ValueError, AttributeError):
            result["unchecked"].append(name)
    return result


def report(title, result, failed):
    lines = [f"# {title}"]
    fixes = result["fix"]
    for heading, items in (("Working well", result["good"]), ("To fix or check", fixes[:MAX_FIXES]), ("Optional", result["optional"])):
        lines += ["", f"## {heading}"] + ([f"- {i}" for i in items] or ["- Nothing."])
    if len(fixes) > MAX_FIXES:
        lines.append(f"\n{len(fixes) - MAX_FIXES} more to fix, shown once the first ones are done.")
    if result["unchecked"] or failed:
        lines += ["", "## Not checked"] + [f"- {i}" for i in result["unchecked"]]
        lines += [f"- API data missing: {name} ({error})" for name, error in failed.items()]
    return "\n".join(lines)


def cloud_problem():
    """The outage announced by Ubiquiti, "" if none, or None if the page cannot be read. No key is sent."""
    run = subprocess.run(["curl", "-q", "-sS", "--fail", "-m", "10", CLOUD_STATUS],
                         capture_output=True, text=True, encoding="utf-8")
    try:
        status = json.loads(run.stdout)["status"]
        return "" if status["indicator"] == "none" else clean(status["description"])
    except (ValueError, KeyError, TypeError):
        return None


def unreachable(host, error, problem):
    """Say why a console does not answer through Site Manager."""
    state, since = (host.get("reportedState") or {}).get("state"), host.get("lastConnectionStateChange")
    if error in ("401", "403"):
        text = "The key may not have access to this console. Check the rights of the account that created it."
    elif state and state != "connected":
        text = f"Site Manager lost contact with this console{f' on {when(since):%Y-%m-%d %H:%M} UTC' if since else ''}. "
        text += ("Check its power, then its internet line. If both work, check on the local network that Remote Management is on "
                 "(Settings > Control Plane > Console), that the console has the right time and a working DNS server, and that "
                 "nothing blocks outgoing TCP ports 443 and 8883. The local network can still work. "
                 "The API cannot show the DNS settings while the console is disconnected: read them on the console itself.")
        country = (host.get("reportedState") or {}).get("country")
        gone = [f"{service} ({left[country]})" for service, _, left in DNS_LEFT if country in left]
        if gone:
            text += f" Public DNS services that leave {COUNTRIES[country]}, with the date: {', '.join(gone)}. Replace them if they are set."
    elif state:
        text = ("Site Manager sees this console as connected, but its Network application does not answer. Try again in a few "
                "minutes: it may be updating or restarting. If it lasts, open it at https://unifi.ui.com.")
    else:
        text = "Site Manager gives no connection state for this console. Open it at https://unifi.ui.com."
    if problem:
        text = f"The UniFi cloud reports a problem: {problem}. It may be the cause, so wait before changing anything. Otherwise: {text}"
    elif problem is None:
        text += " The UniFi cloud status could not be checked: see https://status.ui.com."
    return f"Not checked: the console did not answer ({error}).\n\n{text}"


def main(live):
    try:
        hosts, sites = by_token("/v1/hosts"), by_token("/v1/sites")
    except FileNotFoundError:
        return "curl is not installed."
    except ApiError as error:
        if str(error) == "401":
            return ("401: the key was refused. Create a Site Manager key at https://unifi.ui.com/settings/api-keys. "
                    "A key made inside a console (Network > Integrations) does not work here.")
        problem = cloud_problem()
        cloud = f" The UniFi cloud reports a problem: {problem}. Try again later." if problem else ""
        return f"Cannot read the UniFi account: {error}. If there is no connection, check that api.ui.com is allowed.{cloud}"
    if not hosts:
        return "This key sees no UniFi console."
    failures = 0
    with ThreadPoolExecutor(6) as pool:
        for host in hosts:
            label = clean((host.get("reportedState") or {}).get("name") or "Console")
            base = f"/v1/connector/consoles/{quote(host['id'], safe=':')}/proxy/network/integration/v1"
            try:
                version, locals_ = get(f"{base}/info").get("applicationVersion"), by_offset(f"{base}/sites")
            except ApiError as error:
                failures += 1
                print(f"# {label}\n\n{unreachable(host, str(error), cloud_problem())}\n")
                continue
            for local in locals_:
                site = next((s for s in sites if s.get("hostId") == host["id"] and (s.get("meta") or {}).get("name") == local.get("internalReference")), {})
                data, failed = collect(host, site, local, base, live, pool)
                print(report(f"{label} / {clean(local.get('name'))} (Network {clean(version)})", run_checks(data), failed) + "\n")
    return "No console could be checked." if failures == len(hosts) else None


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--live"]):
        sys.exit("Usage: audit.py [--live]")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main("--live" in sys.argv))
