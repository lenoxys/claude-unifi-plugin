---
description: Install the UniFi plugin for Claude Code, create a UniFi Site Manager API key and check that it works. Includes fixes for the 401 error.
---

# Install and connect

You need Claude Code, `curl`, and Python 3.9 or later available as `python3`. Python runs the audit and the confirmation prompt.

## 1. Add the plugin

In Claude Code, run these two commands, one after the other:

```
/plugin marketplace add lenoxys/claude-unifi-plugin
```

```
/plugin install unifi@claude-unifi-plugin
```

## 2. Create a Site Manager key

Open [unifi.ui.com/settings/api-keys](https://unifi.ui.com/settings/api-keys) and create a key.

::: warning Use the right page
A key made inside a console, under **Network > Integrations**, works only on that console. This plugin uses the cloud API, which refuses such a key with a `401` error.
:::

## 3. Give the key to Claude Code

Never paste the key into the chat.

::: code-group

```sh [macOS, Linux]
# Add this line to ~/.zshrc or ~/.bashrc
export UNIFI_API_KEY="your-key"
```

```powershell [Windows]
setx UNIFI_API_KEY "your-key"
```

:::

Then open a new terminal and restart Claude Code.

In a **Claude Code cloud session**, ask Claude to connect to UniFi instead. It opens a secure form.

## 4. Check it

Ask: "Check my UniFi key." Then try "Is my network healthy?"

## If it does not work

| Message | Meaning | What to do |
|---|---|---|
| `401` or `unauthorized` | Wrong key, most often one made inside a console | Create a key on the page in step 2 |
| Host blocked, no connection | Your network or cloud environment blocks `api.ui.com` | Allow this host. A new key will not help |
| `python3` not found | Python is missing | Install it. Without it, there is no scripted audit and no confirmation prompt |

Something else? [Report a problem](https://github.com/lenoxys/claude-unifi-plugin/issues). Leave out your key, addresses and device names.

## Update

```sh
claude plugin marketplace update claude-unifi-plugin
```

```sh
claude plugin update unifi@claude-unifi-plugin
```

Then restart Claude Code. It shows the old and new version numbers, not what changed: see the [changelog](/changelog).

To update automatically, run `/plugin`, open **Marketplaces**, select `claude-unifi-plugin` and turn on auto-update. It is off by default for marketplaces like this one.
