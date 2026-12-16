"""TTN Meta distribution. Preview by default. No token in URLs or logs."""
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.error import HTTPError, URLError

from lxml import html

BASE = "https://globtechco.github.io/ttn-finans/"
REPO = "GlobTechCo/ttn-finans"
HOST = {"facebook": "graph.facebook.com", "instagram": "graph.facebook.com",
        "threads": "graph.threads.net"}
ENV = os.environ


def check(ok, message):
    if not ok:
        raise ValueError(message)


def report(message):
    print(message, flush=True)
    if ENV.get("GITHUB_STEP_SUMMARY"):
        with open(ENV["GITHUB_STEP_SUMMARY"], "a") as f:
            print(message + "\n", file=f)


def new_files(staged):
    args = ["--cached"] if staged else ["HEAD^", "HEAD"]
    return subprocess.check_output(["git", "diff", *args, "--no-renames",
                                    "--diff-filter=A", "--name-only", "--", "*.html"],
                                   text=True).splitlines()


def article(file):
    check(re.fullmatch(r"[a-z0-9][a-z0-9-]*\.html", file), "Unexpected filename")
    doc = html.fromstring(Path(file).read_text(encoding="utf-8"))
    url = BASE + file
    check(doc.xpath('//link[@rel="canonical"]/@href') == [url], "Canonical mismatch")
    title, = doc.xpath("//h1")
    deck, = doc.xpath('//meta[@name="description"]/@content')
    date, = doc.xpath('//meta[@property="article:published_time"]/@content')
    cover, = doc.xpath('//img[contains(@class,"article-hero-image")]/@src')
    check(re.fullmatch(r"assets/editorial/[\w-]+\.webp", cover), "Unexpected cover")
    return dict(slug=file[:-5], url=url, title=" ".join(title.text_content().split()),
                deck=" ".join(deck.split()), date=date, cover=cover,
                jpeg="assets/social/" + file[:-5] + "-instagram.jpg")


def batch(staged=False):
    rows = []
    for file in new_files(staged):
        if "/" in file or "article:published_time" not in Path(file).read_text():
            continue
        item = article(file)
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(item["date"])).total_seconds()
        if 0 <= age <= 86400:
            rows.append(item)
    check(len(rows) <= 12, "Unexpected batch size")
    return rows


def prepare(rows):
    from PIL import Image
    for row in rows:
        with Image.open(row["cover"]) as src:
            check(0.8 <= src.width / src.height <= 1.91, "Instagram aspect ratio")
            image = src.convert("RGB")
            image.thumbnail((1080, 1350), Image.Resampling.LANCZOS)
            Path(row["jpeg"]).parent.mkdir(parents=True, exist_ok=True)
            image.save(row["jpeg"], quality=92, optimize=True)


def copy_for(row, network):
    link = row["url"] + "?" + urlencode(dict(utm_source=network, utm_medium="social",
                                            utm_campaign="ttn_articles", utm_content=row["slug"]))
    title, deck = row["title"], row["deck"]
    if network == "facebook":
        return {"message": title + "\n\n" + deck, "link": link}
    if network == "instagram":
        return {"caption": title + "\n\n" + deck + "\n\n" + link + "\n\n#TTNFinance",
                "image_url": BASE + row["jpeg"]}
    text = deck + "\n\n" + link
    if len(text) > 500:
        text = title + "\n\n" + link
    check(len(text) <= 500, "Threads length")
    return {"media_type": "TEXT", "text": text}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(url, token=None, data=None, raw=False):
    headers = {"User-Agent": "TTN-Finance-Publisher"}
    if token:
        headers["Authorization"] = "Bearer " + token
    payload = None if data is None else urlencode(data).encode()
    for attempt in range(3):
        try:
            with build_opener(NoRedirect).open(Request(url, payload, headers), timeout=20) as res:
                body = res.read()
                return body if raw else json.loads(body)
        except HTTPError as exc:
            if payload is not None or exc.code < 500 or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if payload is not None or attempt == 2:
                raise
        time.sleep(3 * (attempt + 1))


def live(row):
    for _ in range(30):
        try:
            doc = html.fromstring(request(row["url"], raw=True).decode())
            if (doc.xpath('//link[@rel="canonical"]/@href') == [row["url"]]
                    and " ".join(doc.xpath("string(//h1)").split()) == row["title"]
                    and request(BASE + row["jpeg"], raw=True) == Path(row["jpeg"]).read_bytes()):
                return
        except (OSError, ValueError):
            pass
        time.sleep(10)
    raise RuntimeError("Deployment not verified")


def api(network, path, data=None):
    version = "v1.0" if network == "threads" else "v27.0"
    return request("https://" + HOST[network] + "/" + version + "/" + path,
                   ENV[network.upper() + "_TOKEN"], data)


def accounts():
    ids = {}
    for net in HOST:
        uid = ENV[net.upper() + "_ID"]
        check(uid.isdecimal(), "Invalid account ID")
        fields = "id,name" if net == "facebook" else "id,username"
        profile = api(net, ("me" if net != "instagram" else uid) + "?fields=" + fields)
        check(profile["id"] == uid, "Account ID mismatch")
        name = profile["name"] if net == "facebook" else profile["username"]
        check(name.casefold() == ("ttn finance" if net == "facebook" else "ttn_finance"),
              "Unexpected account")
        ids[net] = uid
    return ids


def reserve(net, slug):
    # Atomic create before sending. Keep the marker on ambiguous failures.
    ref = "refs/tags/ttn-social/" + net + "/" + slug
    url = "https://api.github.com/repos/" + REPO + "/git/"
    token = ENV["GH_TOKEN"]
    req = Request(url + "refs", json.dumps(dict(ref=ref, sha=ENV["SITE_SHA"])).encode(),
                  {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with build_opener(NoRedirect).open(req, timeout=20) as response:
            check(response.status == 201, "Claim failed")
        return True
    except HTTPError as exc:
        if exc.code != 422 or request(url + "ref/" + ref[5:], token)["ref"] != ref:
            raise
        return False


def post(net, uid, payload):
    if net == "facebook":
        return api(net, uid + "/feed", payload)["id"]
    edge, field = ("media", "status_code") if net == "instagram" else ("threads", "status")
    cid = api(net, uid + "/" + edge, payload)["id"]
    check(str(cid).isdecimal(), "Bad container")
    for _ in range(15):
        time.sleep(5)
        state = api(net, str(cid) + "?fields=" + field)[field]
        if state == "FINISHED":
            return api(net, uid + "/" + edge + "_publish", {"creation_id": cid})["id"]
        check(state == "IN_PROGRESS", "Container rejected")
    raise TimeoutError("Container pending")


def publish(rows):
    check(ENV.get("TTN_META_MODE") == "live" and ENV.get("GITHUB_REPOSITORY") == REPO
          and ENV.get("GITHUB_REF") == "refs/heads/main", "Publishing disabled")
    ids = accounts()
    failed = False
    for i, row in enumerate(rows):
        if i:
            time.sleep(120)
        live(row)
        for net, uid in ids.items():
            label = net + " / " + row["slug"]
            try:
                payload = copy_for(row, net)
                if not reserve(net, row["slug"]):
                    report(label + " already reserved. Verify the previous run.")
                    continue
                result = str(post(net, uid, payload))
                check(re.fullmatch(r"[0-9_]+", result), "Invalid post ID")
                report(label + " published, ID " + result)
            except Exception as exc:
                failed = True
                report(label + " failed. Check before retrying. " + type(exc).__name__
                       + " " + str(getattr(exc, "code", "")))
    check(not failed, "One or more destinations failed")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) == 2 else "preview"
    if mode == "prepare":
        prepare(batch(staged=True))
    elif mode == "publish":
        publish(batch())
    else:
        for row in batch():
            print(json.dumps([copy_for(row, net) for net in HOST], ensure_ascii=False))
