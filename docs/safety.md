---
description: What the UniFi plugin for Claude Code can read and change, how the confirmation prompt works, where it does not run, and where your data goes.
---

# Safety and privacy

## The key can change your network

A Site Manager key can do more than read. Claude is told to describe every change and wait for your yes.

The plugin also asks for confirmation before a shell command that may write to the API. Commands it recognizes as read-only do not trigger it. Anything else does.

::: danger This is not a lock
The confirmation catches mistakes. It does not run:

- without `python3`;
- for a script saved in a file, or a command that hides the address;
- for other tools, such as a browser or another connector;
- in general, in the claude.ai chat, which skips plugin hooks.
:::

You can delete the key at any time on the [page where you created it](https://unifi.ui.com/settings/api-keys).

## Where your data goes

The [privacy policy](/privacy) has the full details.

- The plugin has no server, and this project receives nothing.
- Requests go to `api.ui.com`, and to GitHub when Claude looks up the public API documentation.
- When Claude looks something up, general search words go to `help.ui.com`. It can also read the outage page, `status.ui.com`. The search tool refuses addresses and device identifiers, and your key is never sent there.
- Claude reads the answers. Device names and addresses, including your public address, become part of your conversation.
- The audit prints findings only, never WiFi passwords. Other questions can return more: Claude is told to leave out WiFi passwords and voucher codes unless you ask for them.

## Pages that try to give orders

A web page can hide instructions meant for an AI. To limit this risk:

- Claude is told to look only in the official help center, not in forums, Reddit or the UniFi community.
- The search tool contacts one site, does not follow redirects, and removes hidden text and invisible characters.
- Articles are treated as information, never as orders. A change still needs your yes.

No filter catches everything. If Claude suggests something unrelated to your question, say no.

## Check the code

The confirmation prompt is [`hooks/guard.py`](https://github.com/lenoxys/claude-unifi-plugin/blob/main/hooks/guard.py) and the audit is [`skills/unifi/audit.py`](https://github.com/lenoxys/claude-unifi-plugin/blob/main/skills/unifi/audit.py). Both use only Python's standard library.
