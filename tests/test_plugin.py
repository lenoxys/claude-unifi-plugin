import copy
import json
import re
import subprocess
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "hooks"), str(ROOT / "skills" / "unifi")]
import audit  # noqa: E402
import guard  # noqa: E402
import kb  # noqa: E402

U = "https://api.ui.com/v1/x"
ASKS = [
    f"curl -X DELETE {U}", f"curl -XDELETE {U}", f"curl -sXPOST {U}", f'curl -X"DELETE" {U}', f"curl --request DELETE {U}",
    f"curl --request=DELETE {U}", f"curl --req DELETE {U}", f"curl -d@f {U}", f"curl -sd '{{}}' {U}", f"curl --json '{{}}' {U}",
    f"curl -F a=b {U}", f"curl -T f {U}", f"curl -G -X DELETE {U}", f"curl -K conf {U}", f"curl {U} --next -X DELETE {U}",
    f"curl {U}; curl -X DELETE {U}", f"curl {U} && curl -X DELETE {U}", f"curl {U}\ncurl -X DELETE {U}", f"curl {U} \\\n -X DELETE",
    f"echo $(curl -X DELETE {U})", f'echo "$(curl -X DELETE "{U}")"', f"echo `curl -X DELETE {U}`", f"cat <(curl -X DELETE {U})",
    f"M=DELETE; curl -X $M {U}", f"curl $OPTS {U}", f'X=-XDELETE; curl "$X" {U}', f"X='-s -XDELETE'; curl $X {U}",
    f"C=curl; $C -X DELETE {U}", f"eval 'curl -X DELETE {U}'", f"bash -c 'curl -X DELETE {U}'", f"echo {U} | xargs curl -X DELETE",
    "curl -X DELETE HTTPS://API.UI.COM/v1/x", 'curl -X DELETE https://api.ui"."com/v1/x', f"wget --post-data=a {U}",
    f"python3 - <<'EOF'\nimport urllib.request\nurllib.request.urlopen('{U}', data=b'')\nEOF", f"bash <<'EOF'\ncurl -X DELETE {U}\nEOF",
    f"cat <<EOF\n$(curl -X DELETE {U})\nEOF", f"cat <<'EOF' | sh\ncurl -X DELETE {U}\nEOF", f"curl -H 'X-HTTP-Method-Override: DELETE' {U}",
    f"Invoke-RestMethod -Method Delete -Uri {U}", f"for i in 1 2; do curl -X DELETE {U}/$i; done", f"timeout 5 curl -X DELETE {U}",
    f"curl 'unclosed {U}", f"curl {U} & curl -X DELETE {U}", f"(curl -X DELETE {U})",
]
SILENT = [
    f"curl {U}", f"curl -sS --fail-with-body -H \"X-API-Key: ${{UNIFI_API_KEY:-placeholder}}\" {U}", f"curl -s {U} | jq '.data[] | select(.a == 1)'",
    f"curl -s {U} | python3 -m json.tool", f"curl -sG --data-urlencode \"filter=type.eq('WIRED')\" {U}", f"curl -X GET {U}", f"curl -sSXGET {U}",
    f'BASE={U}; curl -s "$BASE/sites" | jq .', f'BASE={U}\ncurl -s "${{BASE}}/sites" 2>/dev/null', f"# read api.ui.com\ncurl -s {U} > out.json 2>&1",
    f'for i in a b; do curl -s "{U}/$i"; done', f'ID=$(curl -s {U} | jq -r .id); curl -s "{U}/$ID"', "grep -r api.ui.com .",
    'git commit -m "Call api.ui.com; use curl -X POST"', "git commit -m \"$(cat <<'EOF'\nUse api.ui.com with curl -X POST\nEOF\n)\"",
    "cat > a.md <<'EOF'\ncurl -X POST https://api.ui.com\nEOF", "echo api.ui.com", "curl -X DELETE https://example.com", "python3 audit.py", "",
]


class Guard(unittest.TestCase):
    def test_asks(self):
        for command in ASKS:
            with self.subTest(command):
                self.assertIsNotNone(guard.reason(command))

    def test_silent(self):
        for command in SILENT:
            with self.subTest(command):
                self.assertIsNone(guard.reason(command))

    def test_documented_examples_are_silent(self):
        blocks = [b for f in (ROOT / "skills").rglob("*.md") for b in re.findall(r"```bash\n(.*?)```", f.read_text(encoding="utf-8"), re.S)]
        self.assertGreaterEqual(len(blocks), 2)
        for block in blocks:
            with self.subTest(block):
                self.assertIsNone(guard.reason(f"BASE={U}\n{block}" if "$BASE" in block else block))

    def test_hook_output(self):
        def run(command):
            event = {"tool_name": "Bash", "tool_input": {"command": command}}
            return subprocess.run([sys.executable, str(ROOT / "hooks" / "guard.py")], input=json.dumps(event), capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(run(f"curl -X DELETE {U}"))["hookSpecificOutput"]["permissionDecision"], "ask")
        self.assertEqual(run(f"curl {U}"), "")


def ap(i, channel, width5=80, width2=20, state="ONLINE", uplink="sw"):
    return {"id": i, "name": i.upper(), "state": state, "features": {"accessPoint": {}}, "uplink": {"deviceId": uplink},
            "interfaces": {"radios": [{"frequencyGHz": 5, "channel": channel, "channelWidthMHz": width5},
                                      {"frequencyGHz": 2.4, "channel": 1, "channelWidthMHz": width2}]}}


def sample(pct):
    return {"lastHeartbeatAt": "2026-01-10T12:00:00Z", "interfaces": {"radios": [{"frequencyGHz": 2.4, "txRetriesPct": pct}]}}


def healthy():
    aps = [ap("a", 36), ap("b", 52)]
    wan = {"avgLatency": 9, "packetLoss": 0, "downtime": 0}
    return {
        "now": datetime(2026, 1, 10, 13, tzinfo=timezone.utc),
        "host": {"latestBackupTime": "2026-01-09T01:00:00Z", "controllers": [{"name": "network", "isInstalled": True}], "wans": [{"ipv4": "8.8.8.8"}]},
        "site": {"statistics": {"gateway": {"ipsMode": "ips"}}},
        "devices": aps, "aps": aps, "all_aps": aps, "stats": {"a": sample(3), "b": sample(4)}, "samples": {"a": [sample(3)], "b": [sample(4)]},
        "isp": [{"data": {"wan": wan}}] * 100, "clients": [{"ipAddress": "10.9.8.20"}], "tags": [], "vpn": [],
        "networks": [{"name": "Home", "enabled": True, "management": "GATEWAY", "ipv4Configuration": {"hostIpAddress": "10.9.8.1", "prefixLength": 24}},
                     {"name": "IoT", "enabled": True, "management": "GATEWAY", "ipv4Configuration": {"hostIpAddress": "10.9.9.1", "prefixLength": 24}}],
        "wifi": [{"name": "W", "enabled": True, "securityConfiguration": {"type": "WPA2_WPA3_PERSONAL"}}],
        "zones": [{"id": "e", "name": "External"}, {"id": "i", "name": "Internal"}], "policies": [],
    }


def forward(ip, **more):
    return {"name": "Fwd", "enabled": True, "action": {"type": "ALLOW"}, "source": {"zoneId": "e"}, "destination": {"zoneId": "i", "trafficFilter": {
        "ipAddressFilter": {"items": [{"type": "IP_ADDRESS", "value": ip}]}, "portFilter": {"items": [{"type": "PORT_NUMBER", "value": 443}]}}}, **more}


class Audit(unittest.TestCase):
    def result(self, change=lambda d: None):
        data = healthy()
        change(data)
        return audit.run_checks(data)

    def expect(self, level, text, change):
        self.assertIn(text, "\n".join(self.result(change)[level]))

    def test_healthy_network_has_nothing_to_report(self):
        result = self.result()
        self.assertEqual((result["fix"], result["optional"], result["unchecked"]), ([], [], []))

    def test_missing_data_is_never_good(self):
        for section, name in {"isp": "internet line", "clients": "open ports and rules", "wifi": "WiFi security", "tags": "access points without WiFi",
                              "networks": "separate networks", "devices": "devices offline", "samples": "WiFi quality", "policies": "open ports and rules",
                              "aps": "5 GHz channels", "site": "intrusion prevention", "host": "backup", "vpn": "remote access"}.items():
            with self.subTest(section):
                self.assertIn(name, self.result(lambda d: d.pop(section))["unchecked"])

    def test_offline(self):
        def change(d, second="2026-01-10T12:00:20Z"):
            d["devices"] = [ap(i, 36, state="OFFLINE") for i in ("a", "b", "c")]
            d["stats"] = {"a": sample(0), "b": {"lastHeartbeatAt": second}, "c": {}}
        self.expect("fix", "A, B. They were lost together", change)
        self.expect("fix", "No recent contact with C", change)
        self.assertNotIn("together", "".join(self.result(lambda d: change(d, "2026-01-10T12:30:00Z"))["fix"]))

    def test_wifi_radio(self):
        self.expect("fix", "A (36), B (44)", lambda d: d["aps"].__setitem__(1, ap("b", 44)))
        self.assertEqual(self.result(lambda d: d["aps"].__setitem__(1, ap("b", 44, uplink="a")))["fix"], [])
        self.assertIn("5 GHz channels", self.result(lambda d: d["aps"].__setitem__(1, ap("b", None)))["unchecked"])
        self.expect("fix", "too wide (40 MHz) on B", lambda d: d["aps"].__setitem__(1, ap("b", 52, width2=40)))
        self.expect("fix", "30 to 40% of the data is sent again (2 measurements)", lambda d: d["samples"].update(a=[sample(30), sample(40)]))
        self.assertEqual(audit.airtime(48, 80), {36, 40, 44, 48})
        self.assertEqual(audit.airtime(60, 40), {60, 64})
        self.assertEqual(audit.airtime(116, 80), {116, 120, 124, 128})
        self.assertEqual(audit.airtime(157, 80), {149, 153, 157, 161})

    def test_internet(self):
        def periods(**wan):
            return lambda d: d.update(isp=[{"data": {"wan": {"avgLatency": 9, "packetLoss": 0, "downtime": 0, **wan}}}] * 100)
        self.expect("fix", "dropped in 100", periods(downtime=30))
        self.expect("fix", "lost data in 100", periods(packetLoss=10))
        self.expect("fix", "slow to respond", periods(avgLatency=300))
        self.assertEqual(self.result(periods(packetLoss=33, avgLatency=0))["fix"], [])

    def test_settings(self):
        self.expect("fix", "30 days old", lambda d: d["host"].update(latestBackupTime="2025-12-11T01:00:00Z"))
        self.expect("optional", "no cloud backup date", lambda d: d["host"].update(latestBackupTime=""))
        self.expect("optional", "network 9.9", lambda d: d["host"]["controllers"][0].update(updateAvailable="9.9"))
        self.expect("optional", "uses WPA2", lambda d: d["wifi"][0]["securityConfiguration"].update(type="WPA2_PERSONAL"))
        self.expect("optional", "without a password", lambda d: d["wifi"][0]["securityConfiguration"].update(type="OPEN"))
        self.expect("optional", "share one network", lambda d: d["networks"].pop())
        self.expect("optional", "prevention is off", lambda d: d["site"]["statistics"]["gateway"].update(ipsMode="disabled"))
        self.expect("optional", "No WiFi is assigned to B", lambda d: (
            d["wifi"][0].update(broadcastingDeviceFilter={"type": "DEVICE_TAGS", "deviceTagIds": ["t"]}), d["tags"].append({"id": "t", "deviceIds": ["a"]})))

    def test_dns(self):
        def server(ip):
            return lambda d: d["networks"][0]["ipv4Configuration"].update(dhcpConfiguration={"dnsServerIpAddressesOverride": [ip, ""]})
        self.expect("optional", "relies on one local DNS", server("10.9.8.20"))
        self.expect("fix", "not in the client list", server("10.9.8.99"))
        self.assertEqual(self.result(server("1.1.1.1"))["optional"], [])

    def test_dns_services_that_left_a_country(self):
        def use(ip, country, day):
            def change(d):
                d["networks"][0]["ipv4Configuration"].update(dhcpConfiguration={"dnsServerIpAddressesOverride": [ip, "8.8.8.8"]})
                d["host"].update(country=country)
                d["now"] = datetime.fromisoformat(f"{day}T12:00:00+00:00")
            return change
        self.expect("fix", "Quad9, which stopped serving France", use("9.9.9.9", 250, "2026-12-24"))
        self.expect("fix", "OpenDNS, which stopped serving Belgium", use("208.67.222.222", 56, "2026-12-17"))
        self.expect("fix", "Cloudflare, which will stop serving Belgium on 2027-01-02", use("1.1.1.1", 56, "2026-12-24"))
        self.expect("fix", "Cloudflare, which stopped serving Belgium", use("1.1.1.1", 56, "2027-01-02"))
        for ip, country in (("9.9.9.9", 56), ("1.1.1.1", 250), ("9.9.9.9", None), ("8.8.8.8", 56)):
            self.assertNotIn("serving", "\n".join(self.result(use(ip, country, "2027-01-02"))["fix"]))
        self.assertLessEqual({c for _, _, left in audit.DNS_LEFT for c in left}, set(audit.COUNTRIES))

    def test_ports_and_remote_access(self):
        self.expect("optional", "443 to 10.9.8.20 (Fwd). Close", lambda d: d["policies"].append(forward("10.9.8.20")))
        self.expect("optional", "not connected now", lambda d: d["policies"].append(forward("10.9.8.77")))
        self.expect("good", "No port is open", lambda d: d["policies"].append(forward("10.9.8.20", enabled=False)))
        self.expect("optional", "1 custom", lambda d: d["policies"].append(forward("10.9.8.20", metadata={"origin": "USER_DEFINED"})))
        nat, vpn = {"wans": [{"ipv4": "192.168.7.2"}]}, [{"enabled": True}]
        common = {"hostIpAddress": "192.168.1.1", "prefixLength": 24}
        self.assertEqual(self.result(lambda d: (d["host"].update(nat), d["networks"][0].update(ipv4Configuration=common)))["optional"], [])
        self.expect("optional", "double NAT", lambda d: (d["host"].update(nat), d.update(vpn=vpn)))
        self.expect("optional", "like many homes", lambda d: (d["networks"][0].update(ipv4Configuration=common), d.update(vpn=vpn)))

    def test_report_limits_fixes_and_shows_gaps(self):
        text = audit.report("T", {"fix": [f"f{i}" for i in range(7)], "optional": [], "good": [], "unchecked": ["backup"]}, {"clients": "500"})
        self.assertIn("f4", text)
        self.assertNotIn("f5", text)
        self.assertIn("2 more to fix", text)
        self.assertIn("## Not checked\n- backup\n- API data missing: clients (500)", text)

    def test_names_cannot_break_the_report(self):
        self.assertEqual(audit.clean("a\n\n# b" + "x" * 99), ("a # b" + "x" * 99)[:60])


def answer(status, body):
    return subprocess.CompletedProcess([], 0, stdout=f"{json.dumps(body)}\n{status}", stderr="")


class Requests(unittest.TestCase):
    def test_pages(self):
        with mock.patch.object(audit, "get", side_effect=[{"data": [1], "nextToken": "n"}, {"data": [2]}]) as get:
            self.assertEqual(audit.by_token("/p"), [1, 2])
            self.assertEqual(get.call_args.kwargs, {"nextToken": "n"})
        with mock.patch.object(audit, "get", side_effect=[{"data": [1, 2], "totalCount": 3}, {"data": [3], "totalCount": 3}]):
            self.assertEqual(audit.by_offset("/p"), [1, 2, 3])

    def test_retry_once_and_hidden_key(self):
        with mock.patch.dict("os.environ", UNIFI_API_KEY="s3cret"), mock.patch.object(audit.time, "sleep") as sleep, \
                mock.patch.object(audit.subprocess, "run", side_effect=[answer(429, "retry after 2.5s"), answer(200, {"ok": 1})]) as run:
            self.assertEqual(audit.get("/p"), {"ok": 1})
            sleep.assert_called_once_with(2.5)
            self.assertNotIn("s3cret", " ".join(run.call_args.args[0]))

    def test_errors_hide_the_answer(self):
        with mock.patch.object(audit.subprocess, "run", return_value=answer(500, "private")):
            with self.assertRaisesRegex(audit.ApiError, "^500$"):
                audit.get("/p")
        with mock.patch.object(audit, "get", side_effect=audit.ApiError("401")):
            self.assertIn("Site Manager key", audit.main(False))

    def test_unreachable_console_says_why(self):
        def why(state="disconnected", error="504", problem=""):
            return audit.unreachable({"reportedState": {"state": state}, "lastConnectionStateChange": "2026-01-02T03:04:05Z"}, error, problem)
        self.assertIn("lost contact with this console on 2026-01-02 03:04 UTC", why())
        self.assertIn("cannot show the DNS settings", why())
        self.assertNotIn("Quad9", why())
        self.assertIn("Quad9", audit.unreachable({"reportedState": {"state": "disconnected", "country": 250}}, "504", ""))
        self.assertIn("sees this console as connected", why("connected"))
        self.assertIn("may not have access", why("connected", "403"))
        self.assertIn("reports a problem: Partial outage", why(problem="Partial outage"))
        self.assertIn("could not be checked", why(problem=None))
        self.assertNotIn("cloud", why())
        self.assertIn("no connection state", audit.unreachable({}, "504", ""))

    def test_cloud_status(self):
        for out, expected in (('{"status": {"indicator": "none", "description": "All good"}}', ""),
                              ('{"status": {"indicator": "major", "description": "Outage"}}', "Outage"), ("", None), ("[]", None)):
            with mock.patch.object(audit.subprocess, "run", return_value=mock.Mock(stdout=out)) as run:
                self.assertEqual(audit.cloud_problem(), expected)
                self.assertNotIn("-H", run.call_args.args[0])

    def test_console_down_is_reported(self):
        host = {"id": "x:1", "reportedState": {"name": "Home", "state": "disconnected"}}
        with mock.patch.object(audit, "by_token", side_effect=[[host], []]), mock.patch.object(audit, "cloud_problem", return_value=""), \
                mock.patch.object(audit, "get", side_effect=audit.ApiError("504")), mock.patch("builtins.print") as out:
            self.assertEqual(audit.main(False), "No console could be checked.")
        self.assertIn("did not answer (504).\n\nSite Manager lost contact with this console. Check", out.call_args.args[0])


class HelpCenter(unittest.TestCase):
    def test_hidden_text_is_removed(self):
        for html in ('<!-- BAD -->', '<script>BAD</script>', '<span style="display: none">BAD</span>',
                     '<div style="FONT-SIZE:0px"><p>BAD</p><br>BAD</div>', '<p hidden>BAD</p>',
                     '<div aria-hidden="true"><img src=x>BAD</div>', '<span style="opacity:0">BAD</span>'):
            self.assertEqual(kb.visible(f"<p>one</p>{html}<p>two</p>"), "one\ntwo", html)
        self.assertEqual(kb.visible('<p style="opacity:0.9">a\u200bb\U000e0041c &amp; d</p>'), "abc & d")

    def test_private_search_words_are_refused(self):
        with mock.patch.object(kb, "get") as get:
            for words in ("192.168.1.4 offline", "aa:bb:cc:dd:ee:ff", "aabbccddeeff", "me@example.com", "fe80::1"):
                with self.assertRaises(SystemExit, msg=words):
                    kb.main([words])
            get.assert_not_called()
            get.return_value = {"results": []}
            for words in ("wireguard no lan access", "802.11r roaming", "network 9.0.108"):
                with mock.patch("builtins.print"):
                    kb.main([words])
            self.assertEqual(get.call_count, 3)

    def test_only_the_help_center_is_contacted_without_a_key(self):
        done = mock.Mock(returncode=0, stdout="{}")
        with mock.patch.object(kb.subprocess, "run", return_value=done) as run:
            kb.get("/x")
        command = run.call_args[0][0]
        self.assertTrue(command[-1].startswith("https://help.ui.com/"))
        self.assertFalse({"-L", "--location", "-H"} & set(command))


class Release(unittest.TestCase):
    def test_changelog_starts_with_the_current_version(self):
        version = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"]
        latest = re.search(r"^## (\S+)", (ROOT / "CHANGELOG.md").read_text(), re.M).group(1)
        self.assertEqual(latest, version)


if __name__ == "__main__":
    unittest.main()
