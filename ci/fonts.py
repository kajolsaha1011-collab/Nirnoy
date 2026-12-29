# বিল্ডের সময় ফন্ট নামিয়ে অ্যাপের ভেতরে রাখে, যাতে ইন্টারনেট ছাড়াও ডিজাইন একই থাকে।
# ব্যর্থ হলে পাতা আগের মতোই Google Fonts থেকে ফন্ট নেবে।
import pathlib, re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()

www = pathlib.Path("www")
page = (www / "index.html").read_text(encoding="utf-8")
links = re.findall(r'<link href="(https://fonts\.googleapis\.com/[^"]+)"[^>]*>', page)
(www / "fonts").mkdir(exist_ok=True)
css, files = "", {}
for link in links:
    text = get(link.replace("&amp;", "&")).decode()
    for subset, block in re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", text, re.S):
        if subset not in ("bengali", "latin"):
            continue
        url = re.search(r"url\((https://[^)]+)\)", block).group(1)
        if url not in files:
            files[url] = f"f{len(files)}.woff2"
            (www / "fonts" / files[url]).write_bytes(get(url))
        css += block.replace(url, files[url]) + "\n"
if not files:
    raise SystemExit("no fonts found")
(www / "fonts" / "fonts.css").write_text(css)
page = re.sub(r'<link href="https://fonts\.googleapis\.com/[^"]+"[^>]*>\n?', "", page)
page = page.replace("</title>", '</title>\n<link href="fonts/fonts.css" rel="stylesheet">', 1)
(www / "index.html").write_text(page, encoding="utf-8")
print(len(files), "font files bundled")
