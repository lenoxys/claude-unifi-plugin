# claude-unifi-plugin

A Claude Code plugin to check and manage a UniFi network through the official cloud API (`api.ui.com`): consoles, sites, devices, clients, WiFi, firewall, vouchers and ISP health. It is a single skill that uses `curl`, with no server to host.

## Install

```
/plugin marketplace add lenoxys/claude-unifi-plugin
/plugin install unifi@claude-unifi-plugin
```

## What to ask

- "Is my network healthy?"
- "Audit my UniFi configuration against best practices."
- "Why is the WiFi slow in the office?"

## API key

Create a **Site Manager** key at https://unifi.ui.com/settings/api-keys. A key made inside a console (Network > Integrations) does not work here.

- On your computer: set `UNIFI_API_KEY` before starting Claude Code.
- In a Claude Code cloud session: Claude opens a secure form for the key. Never paste it into the chat.

The key can change your console's settings. The skill tells Claude to ask before every change, but that is an instruction, not a technical block.

Unofficial plugin, not affiliated with or endorsed by Ubiquiti. UniFi and its logo are trademarks of Ubiquiti Inc., used here only to identify the product this plugin works with.
