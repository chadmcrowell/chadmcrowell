import re
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

CHANNEL_ID = "UCx7E_P2wfbQfEXyCRJ6VaZQ"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def is_short(video_id):
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(f"https://www.youtube.com/shorts/{video_id}", method="HEAD")
    try:
        return opener.open(req, timeout=10).status == 200
    except urllib.error.HTTPError:
        return False
    except Exception:
        return False


def render(items, width):
    rows = []
    for vid, title in items:
        safe = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        url = f"https://www.youtube.com/watch?v={vid}"
        img = f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg"
        rows.append(
            f'<tr><td><a href="{url}"><img src="{img}" width="{width}" alt="{safe}"></a></td>'
            f'<td><a href="{url}">{safe}</a></td></tr>'
        )
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def replace(text, tag, body):
    pattern = re.compile(rf"(<!-- {tag}:START -->).*?(<!-- {tag}:END -->)", re.S)
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(2)}", text)


root = ET.fromstring(urllib.request.urlopen(FEED, timeout=15).read())
videos, shorts = [], []
for e in root.findall("a:entry", NS):
    vid = e.find("yt:videoId", NS).text
    title = e.find("a:title", NS).text
    (shorts if is_short(vid) else videos).append((vid, title))

readme = open("README.md", encoding="utf-8").read()
readme = replace(readme, "VIDEOS", render(videos[:3], 200))
readme = replace(readme, "SHORTS", render(shorts[:3], 120))
open("README.md", "w", encoding="utf-8").write(readme)
