"""Posting and insights for Instagram, the Facebook Page and X. No secrets are ever printed or written to disk.

Instagram has two ways in, picked by which secret exists:
  META_PAGE_TOKEN  Facebook Login: a Page access token for the "Archi Studio" Page (it never expires). The same token
                   posts to the Page and, through the Page's linked Instagram account, to Instagram (graph.facebook.com).
  IG_TOKEN         Instagram Login (like ig-queue): a long-lived Instagram user token, valid 60 days, refreshed by
                   the weekly insights run (graph.instagram.com). Used for Instagram only.
X uses OAuth 1.0a user keys (X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET). X charges per post.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
import urllib.parse
from pathlib import Path

GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION", "v23.0")
FB_PAGE_ID = os.environ.get("FB_PAGE_ID") or "61597583857626"


def _requests():
    import requests  # installed in CI; imported late so rendering works without it
    return requests


class ApiError(RuntimeError):
    pass


def _check(r, what: str) -> dict:
    try:
        j = r.json()
    except Exception:
        j = {}
    if r.status_code >= 300 or (isinstance(j, dict) and j.get("error")):
        e = j.get("error") if isinstance(j, dict) else None
        msg = (e.get("message") if isinstance(e, dict) else e) or (j.get("detail") if isinstance(j, dict) else "") or r.text[:300]
        if isinstance(e, dict) and e.get("error_user_msg"):
            msg += f" ({e['error_user_msg']})"
        if isinstance(j, dict) and j.get("errors"):
            msg += " " + json.dumps(j["errors"])[:300]
        raise ApiError(f"{what}: HTTP {r.status_code}: {msg}")
    return j


SECRET_NAMES = ("META_PAGE_TOKEN", "IG_TOKEN", "X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET",
                "SECRETS_PAT", "CLAUDE_CODE_OAUTH_TOKEN", "RESEND_API_KEY", "GMAIL_APP_PASSWORD")


def scrub(text: str) -> str:
    """Remove any secret value (and anything that looks like an access_token=...) from text before it is logged,
    emailed or committed."""
    text = str(text)
    for n in SECRET_NAMES:
        v = os.environ.get(n)
        if v and len(v) > 8:
            text = text.replace(v, "***")
    return re.sub(r"(access_token=)[^&\s\"']+", r"\1***", text)


def enabled(name: str) -> bool:
    return (os.environ.get(f"{name}_ENABLED") or "").strip().lower() in ("1", "true", "yes", "on")


def x_browser() -> bool:
    """X_MODE=browser: GitHub only makes the X post (slides + text in the run's artifact); a scheduled task on the
    owner's Mac posts it through X's own composer in Chrome. Ignored when X_ENABLED (the paid API) is on."""
    return (os.environ.get("X_MODE") or "").strip().lower() == "browser" and not enabled("X")


# ------------------------------------------------------------------ Meta (Facebook Page + Instagram)

class Meta:
    def __init__(self) -> None:
        self.page_token = os.environ.get("META_PAGE_TOKEN") or ""
        self.ig_token = os.environ.get("IG_TOKEN") or ""
        # IG_TOKEN wins for Instagram unless IG_LOGIN=facebook says to post through the Page token
        self.ig_via_instagram = bool(self.ig_token) and (os.environ.get("IG_LOGIN") or "").lower() != "facebook"
        self._ig_user = os.environ.get("IG_USER_ID") or ""

    # -- low level
    def _base(self, ig: bool) -> str:
        host = "graph.instagram.com" if (ig and self.ig_via_instagram) else "graph.facebook.com"
        return f"https://{host}/{GRAPH_VERSION}"

    def _token(self, ig: bool) -> str:
        t = self.ig_token if (ig and self.ig_via_instagram) else self.page_token
        if not t:
            raise ApiError("no token: set META_PAGE_TOKEN (or IG_TOKEN for Instagram Login)")
        return t

    def get(self, path: str, ig: bool = False, **params) -> dict:
        rq = _requests()
        r = rq.get(self._base(ig) + path, params=params, headers={"Authorization": f"Bearer {self._token(ig)}"}, timeout=60)
        return _check(r, f"GET {path}")

    def post(self, path: str, ig: bool = False, files=None, **data) -> dict:
        rq = _requests()
        r = rq.post(self._base(ig) + path, data={**data, "access_token": self._token(ig)}, files=files, timeout=180)
        return _check(r, f"POST {path}")

    # -- Instagram
    def ig_user(self) -> str:
        if self._ig_user:
            return self._ig_user
        if self.ig_via_instagram:
            self._ig_user = str(self.get("/me", ig=True, fields="user_id,username")["user_id"])
        else:
            acct = self.get(f"/{FB_PAGE_ID}", fields="instagram_business_account").get("instagram_business_account") or {}
            if not acct.get("id"):
                raise ApiError("the Facebook Page has no linked Instagram professional account yet")
            self._ig_user = acct["id"]
        return self._ig_user

    def _wait_container(self, cid: str, minutes: int = 5) -> None:
        for _ in range(minutes * 6):
            s = self.get(f"/{cid}", ig=True, fields="status_code,status")
            if s.get("status_code") in ("FINISHED", "PUBLISHED"):
                return
            if s.get("status_code") in ("ERROR", "EXPIRED"):
                raise ApiError(f"Instagram container {s.get('status_code')}: {s.get('status', '')}")
            time.sleep(10)
        raise ApiError("Instagram container still processing after %d min" % minutes)

    def post_instagram(self, image_urls: list[str], caption: str) -> dict:
        uid = self.ig_user()
        children = []
        for u in image_urls:
            c = self.post(f"/{uid}/media", ig=True, image_url=u, is_carousel_item="true")
            children.append(c["id"])
        for c in children:
            self._wait_container(c)
        parent = self.post(f"/{uid}/media", ig=True, media_type="CAROUSEL", children=",".join(children), caption=caption)
        self._wait_container(parent["id"])
        pub = self.post(f"/{uid}/media_publish", ig=True, creation_id=parent["id"])
        link = ""
        try:
            link = self.get(f"/{pub['id']}", ig=True, fields="permalink").get("permalink", "")
        except ApiError:
            pass
        return {"id": pub["id"], "url": link}

    # -- Facebook Page
    def post_facebook(self, files: list[Path], message: str) -> dict:
        ids = []
        for f in files:
            with open(f, "rb") as fh:
                r = self.post(f"/{FB_PAGE_ID}/photos", files={"source": (f.name, fh, "image/jpeg")}, published="false")
            ids.append(r["id"])
        data = {"message": message}
        for i, pid in enumerate(ids):
            data[f"attached_media[{i}]"] = json.dumps({"media_fbid": pid})
        r = self.post(f"/{FB_PAGE_ID}/feed", **data)
        link = ""
        try:
            link = self.get(f"/{r['id']}", fields="permalink_url").get("permalink_url", "")
        except ApiError:
            pass
        return {"id": r["id"], "url": link}

    # -- checks and insights
    def whoami(self) -> dict:
        out = {}
        if self.page_token:
            p = self.get(f"/{FB_PAGE_ID}", fields="name,instagram_business_account{username}")
            out["facebook_page"] = p.get("name")
            out["instagram_via_page"] = (p.get("instagram_business_account") or {}).get("username") or "(no Instagram account linked)"
        if self.ig_token:
            out["instagram_login"] = self.get("/me", ig=True, fields="username").get("username")
        return out

    def ig_insights(self, media_id: str) -> dict:
        val = lambda m: (m.get("values") or [{}])[0].get("value", (m.get("total_value") or {}).get("value"))
        r = self.get(f"/{media_id}/insights", ig=True, metric="reach,saved,shares,likes,comments,total_interactions")
        out = {m["name"]: val(m) for m in r.get("data", [])}
        try:  # newer metric; ask separately so an older API version can't fail the whole call
            out.update({m["name"]: val(m) for m in self.get(f"/{media_id}/insights", ig=True, metric="views").get("data", [])})
        except ApiError:
            pass
        return out

    def fb_insights(self, post_id: str) -> dict:
        out = {}
        p = self.get(f"/{post_id}", fields="shares,reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0)")
        out["shares"] = (p.get("shares") or {}).get("count", 0)
        out["reactions"] = ((p.get("reactions") or {}).get("summary") or {}).get("total_count", 0)
        out["comments"] = ((p.get("comments") or {}).get("summary") or {}).get("total_count", 0)
        try:
            r = self.get(f"/{post_id}/insights", metric="post_impressions_unique,post_clicks")
            for m in r.get("data", []):
                out[m["name"]] = (m.get("values") or [{}])[0].get("value")
        except ApiError as e:
            out["insights_error"] = scrub(e)[:160]
        return out

    def refresh_ig_token(self) -> str | None:
        """Instagram Login tokens live 60 days; each refresh restarts the clock. Returns a new token string if Meta
        issued a different one (the caller stores it), else None."""
        if not (self.ig_token and self.ig_via_instagram):
            return None
        rq = _requests()
        r = rq.get("https://graph.instagram.com/refresh_access_token", params={"grant_type": "ig_refresh_token"},
                   headers={"Authorization": f"Bearer {self.ig_token}"}, timeout=60)
        j = _check(r, "refresh IG token")
        new = j.get("access_token") or ""
        return new if new and new != self.ig_token else None


# ------------------------------------------------------------------ X

class X:
    API = "https://api.x.com/2"

    def __init__(self) -> None:
        self.ck = os.environ.get("X_API_KEY") or ""
        self.cs = os.environ.get("X_API_SECRET") or ""
        self.tk = os.environ.get("X_ACCESS_TOKEN") or ""
        self.ts = os.environ.get("X_ACCESS_SECRET") or ""
        if not all((self.ck, self.cs, self.tk, self.ts)):
            raise ApiError("X keys missing: X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET")

    def _auth(self, method: str, url: str, params: dict | None = None) -> str:
        enc = lambda s: urllib.parse.quote(str(s), safe="~-._")
        oauth = {"oauth_consumer_key": self.ck, "oauth_nonce": secrets.token_hex(16), "oauth_signature_method": "HMAC-SHA1",
                 "oauth_timestamp": str(int(time.time())), "oauth_token": self.tk, "oauth_version": "1.0"}
        allp = sorted((enc(k), enc(v)) for k, v in {**(params or {}), **oauth}.items())
        base = "&".join([method.upper(), enc(url), enc("&".join(f"{k}={v}" for k, v in allp))])
        key = f"{enc(self.cs)}&{enc(self.ts)}"
        oauth["oauth_signature"] = base64.b64encode(hmac.new(key.encode(), base.encode(), hashlib.sha1).digest()).decode()
        return "OAuth " + ", ".join(f'{enc(k)}="{enc(v)}"' for k, v in sorted(oauth.items()))

    def upload(self, f: Path) -> str:
        rq = _requests()
        url = f"{self.API}/media/upload"
        with open(f, "rb") as fh:
            r = rq.post(url, headers={"Authorization": self._auth("POST", url)},
                        files={"media": (f.name, fh, "image/jpeg")},
                        data={"media_category": "tweet_image", "media_type": "image/jpeg"}, timeout=120)
        j = _check(r, "X media upload")
        d = j.get("data") or j
        return str(d.get("id") or d.get("media_id_string") or d.get("media_id"))

    def post(self, text: str, files: list[Path]) -> dict:
        rq = _requests()
        media = [self.upload(f) for f in files[:4]]
        url = f"{self.API}/tweets"
        body = {"text": text}
        if media:
            body["media"] = {"media_ids": media}
        r = rq.post(url, headers={"Authorization": self._auth("POST", url), "Content-Type": "application/json"},
                    data=json.dumps(body), timeout=60)
        tid = _check(r, "X post")["data"]["id"]
        return {"id": tid, "url": f"https://x.com/archistudioai/status/{tid}"}

    def whoami(self) -> dict:
        rq = _requests()
        url = f"{self.API}/users/me"
        r = rq.get(url, headers={"Authorization": self._auth("GET", url)}, timeout=30)
        return {"x": _check(r, "X users/me")["data"].get("username")}
