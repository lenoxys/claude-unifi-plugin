---
description: Privacy policy of the unofficial UniFi plugin for Claude Code. What it reads, which sites it contacts, what is kept and how to delete it.
---

# Privacy policy

In effect from 24 December 2026. It covers the `unifi` plugin for Claude Code and this website, both published by [lenoxys](https://github.com/lenoxys).

**In short:** the plugin runs on your computer, or in your Claude Code cloud session. It has no server, no analytics and no advertising. The publisher receives no data from it.

## What the plugin reads

- **Your UniFi API key**, from the `UNIFI_API_KEY` variable. In a Claude Code cloud session, you give the key to Claude Code, which adds it to requests to `api.ui.com`.
- **Your UniFi account and network**, when you ask a question that needs them. This includes consoles, sites, devices, settings, internet line measurements, your public address, and the connected clients with their names, IP and MAC addresses. WiFi settings can contain passwords, and guest vouchers contain codes.
- **Shell commands Claude is about to run**, to decide whether to ask for your confirmation. This check happens on the spot and sends nothing.

Names of clients can identify people in your home or company. Use the plugin only on a network you are allowed to manage.

## Where data goes

| Destination | When | What is sent |
|---|---|---|
| `api.ui.com` (Ubiquiti) | You ask about your network, or approve a change | Your key, the identifiers of the consoles, sites or devices concerned, and the content of the change |
| `help.ui.com` (Ubiquiti) | Claude looks something up in the help center | Search words or an article number |
| `status.ui.com` (Ubiquiti) | A console or the UniFi cloud does not answer, or Claude checks for an outage | Nothing about your network |
| `raw.githubusercontent.com` (GitHub) | Claude reads the public API documentation | The version number of the UniFi Network application |

Like any website, each one also sees the internet address the request comes from. The plugin sends your key only to `api.ui.com`.

Claude is told to search with general words. The search tool refuses email addresses, IP addresses and MAC addresses, but it cannot recognize a name.

**Claude reads the answers.** They become part of your conversation, which Anthropic processes under the terms of your Claude plan. The audit prints findings only, without WiFi passwords, but these still describe your network. Claude is told to leave out WiFi passwords and voucher codes unless you ask for them. They can still be in the raw answer it reads.

## How data is used

Only to answer your questions and make the changes you approve. The publisher does not sell or share data, or use it to train models, because the publisher does not receive any.

## How long data is kept

- **By the plugin:** nothing. It has no database, log or cache. If Claude saves an answer to a file while it works, that file stays where Claude put it until you or your system delete it.
- **By Claude:** your conversation is kept according to your Claude settings and Anthropic's policy.
- **By Ubiquiti and GitHub:** according to their own policies.

## Your choices

- Delete the key at any time on the [page where you created it](https://unifi.ui.com/settings/api-keys). The plugin then loses access to your network.
- Remove `UNIFI_API_KEY` from your computer, or from your cloud session settings.
- Uninstall the plugin with `claude plugin uninstall unifi@claude-unifi-plugin`.
- Delete your Claude conversations to remove what they contain.

## This website and bug reports

This website has no analytics and no advertising. GitHub hosts it and sees the internet address of visitors. Your browser remembers the light or dark theme.

Bug reports on GitHub are public. Leave out your key, addresses and device names.

## Policies of the other services

- [Anthropic](https://www.anthropic.com/legal/privacy)
- [Ubiquiti](https://ui.com/legal/privacypolicy/)
- [GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)

## Changes and contact

Changes to this policy are listed in the [changelog](/changelog), and earlier versions stay in the [page history](https://github.com/lenoxys/claude-unifi-plugin/commits/main/docs/privacy.md).

For a question, [open an issue](https://github.com/lenoxys/claude-unifi-plugin/issues). It is public, so leave out personal details.

See also [Safety and privacy](/safety) for the confirmation prompt and its limits.
