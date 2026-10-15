import re, urllib.request, os, hashlib
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
fams = [
 "Plus+Jakarta+Sans:ital,wght@0,400..800;1,400..800",
 "JetBrains+Mono:wght@400..700",
 "Caveat:wght@500..700",
 "Fraunces:ital,opsz,wght@0,9..144,500..800;1,9..144,500..800",
]
out_css = []
for f in fams:
    url = f"https://fonts.googleapis.com/css2?family={f}&display=block"
    css = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read().decode()
    # keep only latin + latin-ext subsets to stay small
    blocks = re.findall(r'/\* ([a-z\-]+) \*/\s*(@font-face \{.*?\})', css, re.S)
    for subset, block in blocks:
        if subset not in ("latin", "latin-ext", "greek", "greek-ext", "symbols"):
            continue
        for u in re.findall(r'url\((https://[^)]+)\)', block):
            name = hashlib.md5(u.encode()).hexdigest()[:12] + ".woff2"
            p = os.path.join("fonts", name)
            if not os.path.exists(p):
                open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30).read())
            block = block.replace(u, "fonts/" + name)
        out_css.append(f"/* {subset} */\n" + block)
open("fonts.css", "w").write("\n".join(out_css))
print(len(out_css), "font-face blocks")
