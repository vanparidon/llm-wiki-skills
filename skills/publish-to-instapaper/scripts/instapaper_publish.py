#!/usr/bin/env python3
"""Push a local Markdown file to Instapaper so it syncs to the Kobo.

Two subcommands:

  auth                 One-time: exchange your Instapaper consumer key/secret +
                       username/password for an OAuth access token (xAuth) and
                       write it to ~/.config/instapaper/credentials.json (chmod 600).
                       Your username/password are used once and never stored.

  publish PATH ...     Convert a Markdown file to HTML and POST it to Instapaper's
                       bookmarks/add with the `content` parameter, so the article
                       lands in the main list (Kobo only syncs the main list, not
                       folders, and does not sync email-in saves — that's why the
                       API + content is required).

Stdlib only (no pip). pandoc is required for Markdown -> HTML.

Get a consumer key/secret first at:
  https://www.instapaper.com/developers/applications/create
(new apps default to Owner Only mode -- your own credentials work immediately,
no review needed unless you want other users to authorize).
"""

import argparse
import base64
import getpass
import hashlib
import hmac
import json
import os
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://www.instapaper.com"
ACCESS_TOKEN_URL = API_BASE + "/api/1/oauth/access_token"
ADD_URL = API_BASE + "/api/1/bookmarks/add"

# Honor XDG_CONFIG_HOME; fall back to ~/.config. The token lives outside any repo.
_CONFIG_HOME = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
CRED_PATH = os.path.join(_CONFIG_HOME, "instapaper", "credentials.json")

# Stable, non-routable base for the deduplication URL. Instapaper dedupes by URL,
# so a deterministic per-file URL means re-publishing replaces the article instead
# of creating a duplicate. resolve_final_url=0 stops Instapaper trying to fetch it.
PLACEHOLDER_BASE = "https://notes.local/"


# --------------------------------------------------------------------------- #
# OAuth 1.0a (HMAC-SHA1) — hand-rolled, stdlib only.
# --------------------------------------------------------------------------- #

def _pct(s):
    """RFC 3986 percent-encoding."""
    return urllib.parse.quote(str(s), safe="")


def _sign(method, url, params, consumer_secret, token_secret=""):
    base_items = sorted((_pct(k), _pct(v)) for k, v in params.items())
    param_str = "&".join("%s=%s" % (k, v) for k, v in base_items)
    base_string = "&".join([method.upper(), _pct(url), _pct(param_str)])
    key = "%s&%s" % (_pct(consumer_secret), _pct(token_secret))
    digest = hmac.new(key.encode(), base_string.encode(), hashlib.sha1).digest()
    return base64.b64encode(digest).decode()


def _oauth_request(url, oauth_params, body_params, consumer_secret, token_secret=""):
    """Sign and POST. oauth_* go in the Authorization header, the rest in the body."""
    all_params = dict(oauth_params)
    all_params.update(body_params)
    all_params["oauth_signature"] = _sign(
        "POST", url, all_params, consumer_secret, token_secret
    )
    auth_header = "OAuth " + ", ".join(
        '%s="%s"' % (_pct(k), _pct(v))
        for k, v in sorted(all_params.items())
        if k.startswith("oauth_")
    )
    body = urllib.parse.urlencode(body_params).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Authorization", auth_header)
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode()


def _base_oauth_params(consumer_key, token=None):
    p = {
        "oauth_consumer_key": consumer_key,
        "oauth_nonce": secrets.token_hex(16),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(int(time.time())),
        "oauth_version": "1.0",
    }
    if token:
        p["oauth_token"] = token
    return p


# --------------------------------------------------------------------------- #
# Credentials
# --------------------------------------------------------------------------- #

def load_creds():
    if not os.path.exists(CRED_PATH):
        sys.exit(
            "No credentials found at %s\nRun: python3 instapaper_publish.py auth" % CRED_PATH
        )
    with open(CRED_PATH) as f:
        return json.load(f)


def save_creds(creds):
    # Lock the parent dir to 0700 (forced even if it already existed looser).
    cred_dir = os.path.dirname(CRED_PATH)
    os.makedirs(cred_dir, mode=0o700, exist_ok=True)
    os.chmod(cred_dir, 0o700)
    # Create 0600 from the start so the token is never briefly world-readable,
    # and fchmod to force 0600 even if the file pre-existed with looser perms.
    fd = os.open(CRED_PATH, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(creds, f, indent=2)
    print("Credentials saved to %s (mode 600)." % CRED_PATH)


# --------------------------------------------------------------------------- #
# Markdown -> HTML
# --------------------------------------------------------------------------- #

def strip_frontmatter(text):
    """Return (title_or_None, body). Pulls `title:` without a YAML dependency."""
    title = None
    if text.startswith("---\n"):
        end = text.find("\n---", 3)
        if end != -1:
            fm = text[4:end]
            m = re.search(r'^title:\s*"?([^"\n]+)"?\s*$', fm, re.MULTILINE)
            if m:
                title = m.group(1).strip()
            body_start = text.find("\n", end + 1)
            text = text[body_start + 1:] if body_start != -1 else ""
    return title, text


def clean_markdown(text):
    """Strip Obsidian-specific syntax; standard Markdown passes through unchanged."""
    # Drop ```dataview ... ``` and ```dataviewjs ... ``` blocks.
    text = re.sub(r"```dataview(js)?\b.*?```", "", text, flags=re.DOTALL)
    # [[Page|Alias]] -> Alias ; [[Page]] -> Page
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    # Callout markers: "> [!note] Title" -> "> Title"
    text = re.sub(r"^(>\s*)\[![a-zA-Z]+\]\s?", r"\1", text, flags=re.MULTILINE)
    return text


def first_h1(text):
    m = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def to_html(md_path, title_override=None):
    with open(md_path, encoding="utf-8") as f:
        raw = f.read()
    fm_title, body = strip_frontmatter(raw)
    body = clean_markdown(body)
    title = title_override or fm_title or first_h1(body) or os.path.basename(md_path)
    # Guarantee exactly one visible heading: if the body has no H1, prepend the
    # title as one. Use pandoc `pagetitle` (sets <title> only) rather than `title`
    # (which renders its own H1 title-block and would duplicate the body heading).
    if not first_h1(body):
        body = "# %s\n\n%s" % (title, body)
    try:
        html = subprocess.run(
            [
                "pandoc", "-f", "gfm", "-t", "html5", "--standalone",
                "--metadata", "pagetitle=" + title,
            ],
            input=body.encode("utf-8"),
            stdout=subprocess.PIPE,
            check=True,
        ).stdout.decode("utf-8")
    except FileNotFoundError:
        sys.exit("pandoc not found. Install it: https://pandoc.org/installing.html")
    return title, html


# --------------------------------------------------------------------------- #
# Subcommands
# --------------------------------------------------------------------------- #

def cmd_auth(args):
    consumer_key = args.consumer_key or input("Instapaper consumer key: ").strip()
    consumer_secret = (
        args.consumer_secret or getpass.getpass("Instapaper consumer secret: ").strip()
    )
    username = input("Instapaper username (email): ").strip()
    password = getpass.getpass("Instapaper password: ")

    oauth_params = _base_oauth_params(consumer_key)
    body_params = {
        "x_auth_username": username,
        "x_auth_password": password,
        "x_auth_mode": "client_auth",
    }
    try:
        resp = _oauth_request(
            ACCESS_TOKEN_URL, oauth_params, body_params, consumer_secret
        )
    except urllib.error.HTTPError as e:
        sys.exit("xAuth failed (%s): %s" % (e.code, e.read().decode(errors="replace")))
    token = dict(urllib.parse.parse_qsl(resp))
    if "oauth_token" not in token:
        sys.exit("Unexpected access_token response: %s" % resp)
    save_creds(
        {
            "consumer_key": consumer_key,
            "consumer_secret": consumer_secret,
            "oauth_token": token["oauth_token"],
            "oauth_token_secret": token["oauth_token_secret"],
        }
    )


def _publish_one(md_path, creds, args):
    title, html = to_html(md_path, args.title)
    url = args.url or PLACEHOLDER_BASE + urllib.parse.quote(
        os.path.relpath(md_path).replace(os.sep, "/")
    )

    if args.dry_run:
        print("--- DRY RUN (nothing sent): %s ---" % md_path)
        print("title:", title)
        print("url:  ", url)
        print("bytes:", len(html.encode("utf-8")))
        print("--- HTML ---")
        print(html)
        return

    oauth_params = _base_oauth_params(creds["consumer_key"], creds["oauth_token"])
    body_params = {
        "url": url,
        "title": title,
        "content": html,
        "resolve_final_url": "0",
    }
    try:
        resp = _oauth_request(
            ADD_URL,
            oauth_params,
            body_params,
            creds["consumer_secret"],
            creds["oauth_token_secret"],
        )
    except urllib.error.HTTPError as e:
        sys.exit("bookmarks/add failed (%s): %s" % (e.code, e.read().decode(errors="replace")))
    print("Sent '%s' to Instapaper. Syncs to Kobo on next WiFi." % title)
    if args.verbose:
        print(resp)


def cmd_publish(args):
    # --title / --url target a single article; refuse to apply them to a batch.
    if len(args.paths) > 1 and (args.title or args.url):
        sys.exit("--title/--url only make sense with a single file.")
    creds = None if args.dry_run else load_creds()
    for md_path in args.paths:
        _publish_one(md_path, creds, args)


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("auth", help="One-time: mint and store an OAuth access token.")
    pa.add_argument("--consumer-key", help="Instapaper OAuth consumer key.")
    pa.add_argument("--consumer-secret", help="Instapaper OAuth consumer secret.")
    pa.set_defaults(func=cmd_auth)

    pp = sub.add_parser("publish", help="Convert Markdown file(s) and send them.")
    pp.add_argument("paths", nargs="+", help="Path(s) to the Markdown file(s).")
    pp.add_argument("--title", help="Override the article title (single file only).")
    pp.add_argument("--url", help="Override the dedup placeholder URL (single file only).")
    pp.add_argument("--dry-run", action="store_true",
                    help="Print the HTML and request without sending anything.")
    pp.add_argument("--verbose", action="store_true", help="Print the API response.")
    pp.set_defaults(func=cmd_publish)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
