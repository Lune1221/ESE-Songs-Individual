#!/usr/bin/env python3
"""ESE のジャンルフォルダを1ファイルずつ取得する(標準ライブラリのみ / a-Shell 対応)
使い方:
  python3 ese_dl.py list                 # ジャンル一覧
  python3 ese_dl.py "02 Anime"           # そのジャンルを ./ESE/02 Anime に保存
途中で止まっても、再実行すれば取得済みファイルはスキップして続きから再開します。
証明書が期限切れのときは、自動で検証をスキップして続行します(無効にするなら ESE_INSECURE=0)。
"""
import json, os, ssl, sys, time, urllib.parse, urllib.request

BASE = os.environ.get("ESE_BASE", "https://ese.tjadataba.se")
REPO = "ESE/ESE"
BRANCH = "master"
OUT = "ESE"
HDR = {"User-Agent": "ese-genre-dl/1.0"}
CTX = None


def get(url, retries=4):
    global CTX
    for i in range(retries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=60, context=CTX)
        except Exception as e:
            reason = getattr(e, "reason", e)
            if isinstance(reason, ssl.SSLCertVerificationError) and CTX is None and os.environ.get("ESE_INSECURE") != "0":
                print("!! 証明書の検証に失敗したため、検証なしで続行します", flush=True)
                CTX = ssl._create_unverified_context()
                continue
            if i == retries - 1:
                raise
            time.sleep(2 * (i + 1))


def api_list(path):
    q = urllib.parse.quote(path)
    url = f"{BASE}/api/v1/repos/{REPO}/contents/{q}?ref={BRANCH}"
    return json.load(get(url))


def walk(path):
    """フォルダを1つずつ辿る(予備の方式。遅い)"""
    for e in api_list(path):
        if e["type"] == "dir":
            yield from walk(e["path"])
        elif e["type"] == "file":
            yield e["path"]


def walk_tree(genre):
    """git/trees API で一括取得。ページサイズに依存せず、最後まで取得する"""
    sha = None
    for e in api_list(""):
        if e["type"] == "dir" and e["name"] == genre:
            sha = e["sha"]
    if not sha:
        raise RuntimeError("ジャンルが見つかりません: " + genre)
    files, seen, page = [], set(), 1
    while True:
        url = f"{BASE}/api/v1/repos/{REPO}/git/trees/{sha}?recursive=true&per_page=1000&page={page}"
        d = json.load(get(url))
        new = []
        for t in d.get("tree") or []:
            k = (t["path"], t["sha"])
            if k not in seen:
                seen.add(k)
                new.append(t)
        files += [genre + "/" + t["path"] for t in new if t["type"] == "blob"]
        print(f"  一覧取得中... {len(files)} 件", flush=True)
        total = d.get("total_count") or 0
        if not new or (total and len(seen) >= total) or page > 5000:
            break
        page += 1
    return files


def download(path):
    dest = os.path.join(OUT, path)
    url = f"{BASE}/{REPO}/media/branch/{BRANCH}/{urllib.parse.quote(path)}"
    r = get(url)
    size = int(r.headers.get("Content-Length") or -1)
    if os.path.exists(dest) and size >= 0 and os.path.getsize(dest) == size:
        r.close()
        return "skip"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    with open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    os.replace(tmp, dest)
    return "ok"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    if sys.argv[1] == "list":
        for e in api_list(""):
            if e["type"] == "dir":
                print(e["name"])
        return
    genre = sys.argv[1]
    print(f"ファイル一覧を取得中: {genre}", flush=True)
    try:
        files = walk_tree(genre)
    except Exception as e:
        print(f"一括取得に失敗({e})。フォルダを順に辿る方式に切り替えます", flush=True)
        files = []
        for p in walk(genre):
            files.append(p)
            if len(files) % 50 == 0:
                print(f"  一覧取得中... {len(files)} 件", flush=True)
    print(f"{len(files)} 個のファイル", flush=True)
    failed = 0
    for i, p in enumerate(files, 1):
        try:
            s = download(p)
        except Exception as e:
            print(f"[{i}/{len(files)}] 失敗: {p} ({e})", flush=True)
            failed += 1
            continue
        print(f"[{i}/{len(files)}] {s}: {p}", flush=True)
        time.sleep(0.2)
    print("完了。失敗があれば、同じコマンドを再実行してください。")
    if failed:
        print(f"失敗: {failed} 件")
        sys.exit(1)


main()
