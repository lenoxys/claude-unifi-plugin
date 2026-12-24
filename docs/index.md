---
layout: home
title: Ask Claude about your UniFi network
hero:
  name: UniFi for Claude Code
  text: Ask Claude about your network
  tagline: Find out who is connected, why the WiFi is slow and what is worth fixing. Free, open source, nothing to host.
  image:
    src: /logo.png
    alt: ""
  actions:
    - theme: brand
      text: Get started
      link: /getting-started
    - theme: alt
      text: What you can ask
      link: /everyday
    - theme: alt
      text: View on GitHub
      link: https://github.com/lenoxys/claude-unifi-plugin
features:
  - title: Everyday questions
    details: Who is on my network? What is this device? Is it my provider or my WiFi? Ask in your own words.
    link: /everyday
  - title: A read-only audit
    details: Channels, backups, open ports, DNS and more, sorted into what works, what to fix and what is optional.
    link: /audit
  - title: VPN help
    details: WireGuard that does not connect, double NAT, or two places that use the same addresses.
    link: /vpn
---

## What an answer looks like

> **You:** Audit my UniFi configuration
>
> **Working well**
> - The internet line was stable over the last 24 hours.
> - The cloud backup is recent.
>
> **To fix**
> - Kitchen AP and Office AP talk over each other on 5 GHz. Give each its own channel.
> - Garden AP has been offline since 18:02. Did you switch it off?
>
> **Optional**
> - Cameras and computers share one network.

This example uses made-up data.

## Independent project

This plugin is unofficial. It is **not affiliated with or endorsed by Ubiquiti or Anthropic**. It uses the official UniFi cloud API, with a key that you create and can delete at any time. Read [Safety and privacy](/safety) before you give it one.
