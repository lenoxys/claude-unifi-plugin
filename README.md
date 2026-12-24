# claude-unifi-plugin

Ask Claude about your UniFi network, in plain words: who is connected, why the WiFi is slow, what is offline, whether the setup is sound. The plugin uses UniFi's official cloud API (`api.ui.com`), with no server to host.

**Documentation:** https://lenoxys.github.io/claude-unifi-plugin/ ([changelog](CHANGELOG.md))

## What to ask

- "Is my network healthy?"
- "Who is on my network? What is this unknown device?"
- "Is it my provider or my WiFi?"
- "Block the tablet every day from 21:00 to 07:00."
- "Audit my UniFi configuration."
- "My VPN does not work from a friend's house."

Part of an audit, with made-up data:

```
## Working well
- The internet line was stable over the last 24 hours (typically 9 ms).

## To fix or check
- Offline since 2026-01-10 18:02 UTC: Garden AP. ...
- These access points talk over each other on 5 GHz: Kitchen AP (36), Office AP (44). ...

## Optional
- All devices share one network (Home). ...
```

## Install

You need Claude Code, `curl`, and Python 3.9 or later as `python3` for the audit and the confirmation prompt.

```
/plugin marketplace add lenoxys/claude-unifi-plugin
/plugin install unifi@claude-unifi-plugin
```

## API key

1. Open https://unifi.ui.com/settings/api-keys and create a **Site Manager** key.
   A key made inside a console (Network > Integrations) does **not** work here.
2. Give it to Claude Code. Never paste it into the chat.
   - **macOS or Linux:** add `export UNIFI_API_KEY="your-key"` to `~/.zshrc` or `~/.bashrc`, then open a new terminal.
   - **Windows (PowerShell):** run `setx UNIFI_API_KEY "your-key"`, then open a new terminal.
   - **Claude Code cloud session:** ask Claude to connect to UniFi. It opens a secure form.
3. Restart Claude Code and ask: "Check my UniFi key."

| Message | Meaning |
|---|---|
| `401` or `unauthorized` | Wrong key, most often one made inside a console |
| Host blocked, no connection | Your network or cloud environment must allow `api.ui.com`. A new key will not help |

## Safety

**The key can change your network.** Claude is told to describe every change and wait for your yes. In addition, the plugin shows a **confirmation prompt** before a shell command that may write to the API.

That prompt catches mistakes. It is not a lock, and it does not run:

- without `python3`;
- for a script saved in a file, or a command that hides the address;
- for other tools, such as a browser or another connector;
- in general, in the claude.ai chat, which skips plugin hooks.

If you want no change at all, do not allow any command that the prompt shows. You can delete the key at any time on the page where you created it.

**What leaves your computer:** requests go to `api.ui.com`, to GitHub for the public API documentation, and to `help.ui.com` and `status.ui.com` when Claude looks up a problem, with general words and without your key. Claude reads the answers, so names, internal addresses and public addresses of your network become part of the conversation. The audit prints findings only, without passwords, but these still describe your network. Details are in the [privacy policy](https://lenoxys.github.io/claude-unifi-plugin/privacy).

To report a vulnerability, see the [security policy](SECURITY.md).

## Limits

The API gives no signal strength, device manufacturer, history or detailed logs, and cannot change WiFi channels. Blocking a device and restarting a PoE port follow the API documentation, but have not been tried on a real console yet. UniFi Protect is not covered.

## Development

```
python3 -m unittest discover tests
```

Unofficial plugin, not affiliated with or endorsed by Ubiquiti. UniFi and its logo are trademarks of Ubiquiti Inc., used here only to identify the product this plugin works with.
