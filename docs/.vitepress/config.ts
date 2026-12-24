import { defineConfig } from "vitepress";

// GitHub Pages serves a project site under /<repo>/. VitePress does not add `base` to raw head tags.
const base = "/claude-unifi-plugin/";
const site = `https://lenoxys.github.io${base}`;
const repo = "https://github.com/lenoxys/claude-unifi-plugin";

export default defineConfig({
  title: "UniFi for Claude Code",
  description:
    "Unofficial Claude Code plugin for UniFi: see who is connected, find out why WiFi is slow, audit your setup and fix a VPN.",
  lang: "en",
  base,
  cleanUrls: true,
  lastUpdated: true,
  sitemap: { hostname: site },
  head: [
    ["link", { rel: "icon", type: "image/png", href: `${base}logo.png` }],
    ["meta", { property: "og:type", content: "website" }],
    ["meta", { property: "og:image", content: `${site}social.png` }],
    ["meta", { name: "twitter:card", content: "summary_large_image" }],
  ],
  transformHead({ pageData, title, description }) {
    if (pageData.isNotFound) return [];
    const url = site + pageData.relativePath.replace(/(index)?\.md$/, "");
    return [
      ["link", { rel: "canonical", href: url }],
      ["meta", { property: "og:url", content: url }],
      ["meta", { property: "og:title", content: title }],
      ["meta", { property: "og:description", content: description }],
    ];
  },
  themeConfig: {
    logo: "/logo.png",
    outline: [2, 3],
    nav: [
      { text: "Guide", link: "/getting-started" },
      { text: "Safety", link: "/safety" },
    ],
    sidebar: [
      {
        text: "Getting started",
        items: [
          { text: "Install and connect", link: "/getting-started" },
          { text: "Safety and privacy", link: "/safety" },
          { text: "Privacy policy", link: "/privacy" },
          { text: "Changelog", link: "/changelog" },
        ],
      },
      {
        text: "Using it",
        items: [
          { text: "Everyday questions", link: "/everyday" },
          { text: "Audit your network", link: "/audit" },
          { text: "Fix a VPN", link: "/vpn" },
        ],
      },
    ],
    search: { provider: "local" },
    socialLinks: [{ icon: "github", link: repo }],
    editLink: { pattern: `${repo}/edit/main/docs/:path` },
    footer: {
      message:
        "Independent and unofficial. Not affiliated with or endorsed by Ubiquiti or Anthropic. " +
        "UniFi is a trademark of Ubiquiti Inc. Claude is a trademark of Anthropic.",
    },
  },
});
