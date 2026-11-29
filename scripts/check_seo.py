#!/usr/bin/env python3
"""Regression checks for Body Progress canonical URL and crawl configuration."""

from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://bodyprogress.koungasolutions.co.nz"
HOME = f"{SITE}/"
PRIVACY = f"{SITE}/privacy.html"


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.open_graph_urls = []
        self.links = []
        self.json_ld = []
        self._script_type = None
        self._script_text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel", "").lower() == "canonical":
            self.canonicals.append(attrs.get("href", ""))
        if tag == "meta" and attrs.get("property", "").lower() == "og:url":
            self.open_graph_urls.append(attrs.get("content", ""))
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "script":
            self._script_type = attrs.get("type", "").lower()
            self._script_text = []

    def handle_data(self, data):
        if self._script_type == "application/ld+json":
            self._script_text.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._script_type == "application/ld+json":
            self.json_ld.append("".join(self._script_text))
            self._script_type = None
            self._script_text = []


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def check_jsonld_urls(value, expected_url):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in {"url", "@id"} and isinstance(child, str):
                check(child == expected_url,
                      f"Structured data {key} must use {expected_url}, found {child}")
            check_jsonld_urls(child, expected_url)
    elif isinstance(value, list):
        for child in value:
            check_jsonld_urls(child, expected_url)


def main():
    home = Document()
    home.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    check(home.canonicals == [HOME], f"Homepage must have exactly one canonical: {home.canonicals}")
    check(home.open_graph_urls == [HOME], f"Homepage og:url must be {HOME}")
    check(not any("index.html" in href.lower() for href in home.links),
          "Homepage navigation should not link to /index.html")

    privacy = Document()
    privacy.feed((ROOT / "privacy.html").read_text(encoding="utf-8"))
    check(privacy.canonicals == [PRIVACY], f"Privacy page must self-canonicalize: {privacy.canonicals}")
    check(not any("index.html" in href.lower() for href in privacy.links),
          "Privacy navigation should link to /, not index.html")
    check("/" in privacy.links, "Privacy page must link to the preferred homepage URL")

    for document, expected_url in ((home, HOME), (privacy, PRIVACY)):
        for block in document.json_ld:
            check_jsonld_urls(json.loads(block), expected_url)

    sitemap = ET.parse(ROOT / "sitemap.xml")
    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locations = [node.text for node in sitemap.findall("sm:url/sm:loc", namespace)]
    check(locations == [HOME, PRIVACY], f"Sitemap must list standalone canonical pages only: {locations}")
    check(all("#" not in location and "index.html" not in location for location in locations),
          "Sitemap contains a fragment or duplicate homepage URL")

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    check(re.search(r"(?im)^Allow:\s*/\s*$", robots) is not None,
          "robots.txt must allow crawling of the site")
    check(f"Sitemap: {SITE}/sitemap.xml" in robots, "robots.txt must reference the preferred sitemap URL")
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    check(manifest.get("start_url") == "/", "Web app manifest start_url must use the homepage root")

    print("SEO regression checks passed.")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, json.JSONDecodeError, ET.ParseError) as error:
        print(f"SEO regression check failed: {error}", file=sys.stderr)
        sys.exit(1)
