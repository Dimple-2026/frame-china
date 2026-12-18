#!/usr/bin/env python3
"""Frame China static site generator.
Reads content/*.json, renders static HTML into dist/. No third-party dependencies.
"""
import json, os, shutil, html
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
STORIES = os.path.join(CONTENT, "stories")
STATIC = os.path.join(ROOT, "static")
DIST = os.path.join(ROOT, "dist")

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def e(s):
    return html.escape(str(s), quote=True)

site = load_json(os.path.join(CONTENT, "site.json"))
stories = []
for fn in sorted(os.listdir(STORIES)):
    if fn.endswith(".json"):
        s = load_json(os.path.join(STORIES, fn))
        s["_file"] = fn
        stories.append(s)
stories.sort(key=lambda s: s.get("date", ""), reverse=True)

BASE = site["url"].rstrip("/")
# Sister site: the practical toolkit for visitors. Linked from every page.
SISTER = "https://tools.inframechina.com"

# ---------- shared fragments ----------
def header():
    nav = "".join(
        f'<a href="{e(n["href"])}">{e(n["label"])}</a>' for n in site["nav"]
    )
    return f'''<header class="site-header"><div class="wrap">
  <a class="brand" href="/">
    <span class="brand-en">{e(site["name_en"])}</span>
    <span class="brand-zh">{e(site["name_zh"])}</span>
  </a>
  <nav class="site-nav">{nav}</nav>
</div></header>'''

def footer():
    links = "".join(
        f'<a href="{e(n["href"])}">{e(n["label"])}</a>' for n in site["nav"]
    )
    return f'''<footer class="site-footer"><div class="wrap">
  <div>
    <div class="brand-en">{e(site["name_en"])}</div>
    <div style="font-size:13px;margin-top:8px;letter-spacing:.2em;color:#8f887c">{e(site["name_zh"])}</div>
  </div>
  <div class="footer-links">{links}<a href="{e(SISTER)}/">China Sorted ↗</a></div>
  <div class="footer-note">{e(site["description"])}<br>&copy; {datetime.now().year} {e(site["author"])}. All rights reserved.</div>
</div></footer>'''

def page(title, description, body, ld=None, og_image="", canonical=None):
    ld_tag = ""
    if ld:
        ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    og = f'<meta property="og:image" content="{e(og_image)}">' if og_image else ""
    canon = canonical or BASE + "/"
    return f'''<!DOCTYPE html>
<html lang="{e(site["lang"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} — {e(site["name_en"])}</title>
<meta name="description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)} — {e(site["name_en"])}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canon)}">
{og}
<link rel="canonical" href="{e(canon)}">
<link rel="stylesheet" href="/static/css/style.css">
{ld_tag}
</head>
<body>
{header()}
{body}
{footer()}
</body>
</html>'''

def card(s):
    return f'''<a class="card" href="/stories/{e(s["slug"])}/">
  <div class="card-media">
    <span class="card-tag">{e(s["scene"])} · {e(s["city"])}</span>
    <img src="{e(s["cover"])}" alt="{e(s["title"])}" loading="lazy">
  </div>
  <div class="card-meta">{e(s["city"])} · {e(s["date"])}</div>
  <div class="card-title">{e(s["title"])}</div>
  <div class="card-title-zh">{e(s["title_zh"])}</div>
  <div class="card-excerpt">{e(s["excerpt"])}</div>
</a>'''

def sister_block(heading, zh, line, cta="Practical China toolkit →"):
    """A small, reusable cross-site nudge toward the visitor toolkit."""
    return f'''<section class="section" style="background:var(--paper-deep)"><div class="wrap">
  <div class="section-head"><h2>{e(heading)}</h2><span class="zh">{e(zh)}</span></div>
  <p style="max-width:660px;line-height:1.8">{e(line)}</p>
  <p style="margin-top:18px"><a class="read-link" href="{e(SISTER)}/">{e(cta)}</a></p>
</div></section>'''

# ---------- home ----------
def build_home():
    feat = stories[0]
    rest = stories[1:]
    cards = "".join(card(s) for s in rest[:3])
    scenes = {}
    for s in stories:
        scenes[s["scene"]] = scenes.get(s["scene"], 0) + 1
    chips = "".join(
        f'<a class="scene-chip" href="/scenes/">{e(k)}<span class="cnt">{v}</span></a>'
        for k, v in sorted(scenes.items())
    )
    ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": site["name_en"],
        "alternateName": site["name_zh"],
        "description": site["description"],
        "url": BASE,
        "inLanguage": "en"
    }
    body = f'''<main>
<section class="hero">
  <div class="hero-media"><img src="{e(feat["cover"])}" alt="China, one scene at a time"></div>
  <div class="hero-content"><div class="wrap">
    <div class="hero-eyebrow">Stories from inside China</div>
    <h1>China, in scenes<br>not <em>sights</em>.</h1>
    <div class="hero-zh">一帧一帧，看见中国</div>
    <p class="hero-sub">{e(site["tagline_en"])} </p>
    <div class="scroll-cue">Scroll to begin ↓</div>
  </div></div>
</section>

<section class="manifesto"><div class="narrow">
  <p>We don't count the monuments.<br>We notice the steam, the noise, the small kindness.<br><em>This is China as it is lived.</em></p>
  <div class="rule"></div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section-head"><h2>The Latest Frame</h2><span class="zh">最新一帧</span><a href="/a-day-in/">All stories →</a></div>
  <div class="feature">
    <a class="card-media feature-media" href="/stories/{e(feat["slug"])}/"><img src="{e(feat["cover"])}" alt="{e(feat["title"])}"></a>
    <div class="feature-body">
      <div class="eyebrow">{e(feat["scene"])} · {e(feat["city"])}</div>
      <h3>{e(feat["title"])}</h3>
      <div class="card-title-zh">{e(feat["title_zh"])}</div>
      <p class="card-excerpt">{e(feat["excerpt"])}</p>
      <a class="read-link" href="/stories/{e(feat["slug"])}/">Read the story →</a>
    </div>
  </div>
</div></section>

<section class="section" style="background:var(--paper-deep)"><div class="wrap">
  <div class="section-head"><h2>More Scenes</h2><span class="zh">更多场景</span><a href="/scenes/">Browse library →</a></div>
  <div class="grid-3">{cards}</div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section-head"><h2>Browse by Moment</h2><span class="zh">按时刻浏览</span></div>
  <div class="scene-strip">{chips}</div>
</div></section>

{sister_block("Actually going to China?", "出发前", "The stories show what daily life here feels like. For the practical side — payments, visa-free entry, budgets, and the exact Chinese words to show a driver or a cashier — use our sister toolkit.", "Sort the logistics on China Sorted →")}
</main>'''
    return page("A window into China, one scene at a time", site["description"], body, ld, feat["cover"])

# ---------- story ----------
def build_story(s):
    paras = "".join(
        f'<p class="{"drop" if i == 0 else ""}">{e(p)}</p>' for i, p in enumerate(s["body"])
    )
    tags = "".join(f"<span>{e(t)}</span>" for t in s["sensory"])
    published = datetime.strptime(s["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc).isoformat()
    story_url = BASE + "/stories/" + s["slug"] + "/"
    # Keep the editorial voice, but make the page discoverable: city + scene keywords.
    desc = f'{s["excerpt"]} A {s["scene"].lower()} scene in {s["city"]}, China — everyday life seen from the inside.'
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": s["title"],
        "description": desc,
        "image": BASE + s["cover"],
        "datePublished": published,
        "author": {"@type": "Person", "name": site["author"]},
        "publisher": {"@type": "Organization", "name": site["name_en"]},
        "mainEntityOfPage": story_url,
        "inLanguage": "en"
    }
    crumb_ld = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Frame China", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "A Day In", "item": BASE + "/a-day-in/"},
            {"@type": "ListItem", "position": 3, "name": s["title"], "item": story_url}
        ]
    }
    ld = {"@context": "https://schema.org", "@graph": [article_ld, crumb_ld]}
    # Related: same city first, then same scene, then newest.
    others = [o for o in stories if o["slug"] != s["slug"]]
    ranked = sorted(others, key=lambda o: (
        0 if o["city"] == s["city"] else 1 if o["scene"] == s["scene"] else 2,
        -int(o.get("date", "0").replace("-", "") or 0)
    ))
    related = "".join(card(o) for o in ranked[:3])
    body = f'''<main>
<div class="article-header"><div class="narrow">
  <div class="eyebrow">{e(s["scene"])} · {e(s["city"])} · {e(s["read_time"])} MIN READ</div>
  <h1>{e(s["title"])}</h1>
  <h1 class="zh">{e(s["title_zh"])}</h1>
  <div class="byline">Seen by {e(s["identity"])} · {e(s["date"])}</div>
</div></div>
<div class="article-hero">
  <img src="{e(s["cover"])}" alt="{e(s["title"])}">
  <div class="caption">{e(s["city"])} — {e(s["scene"])}</div>
</div>
<article class="article-body"><div class="narrow">
  {paras}
  <div class="sensory-tags">{tags}</div>
  <div class="extras">
    <div class="extra-block">
      <div class="extra-label">旁白 / Voiceover</div>
      <div class="voiceover">{e(s["voiceover"])}</div>
    </div>
    <div class="extra-block">
      <div class="extra-label">视频提示词 / Video Prompt</div>
      <div class="prompt-box">{e(s["video_prompt"])}<div class="hint">15-second vertical short · for AI video tools</div></div>
    </div>
  </div>
</div></article>

<section class="section" style="background:var(--paper-deep)"><div class="wrap">
  <div class="section-head"><h2>More Frames</h2><span class="zh">继续看</span><a href="/a-day-in/">All stories →</a></div>
  <div class="grid-3">{related}</div>
</div></section>

{sister_block("Going to " + s["city"] + "?", "实用信息", "Before you go, sort out payments, entry rules and the Chinese phrases you'll actually need on the ground.", "Practical China toolkit →")}
</main>'''
    return page(s["title"], desc, body, ld, s["cover"], canonical=story_url)

# ---------- list pages ----------
def list_page(title, zh, intro, items, path):
    body = f'''<main><div class="wrap">
  <div class="page-head"><h1>{e(title)}</h1><div class="zh">{e(zh)}</div><p>{e(intro)}</p></div>
  <div class="grid-3">{items}</div>
</div>
{sister_block("Planning a trip?", "出发前", "Sort the practical side first: payments, visa-free entry, budgets and the Chinese phrases you can show to staff.", "Open China Sorted →")}
</main>'''
    return page(title, intro + " Everyday life in China, one scene at a time.", body, canonical=BASE + path)

def build_about():
    intro = "Frame China is a window into the China that guidebooks skip — everyday life, seen by the people actually living it."
    body = f'''<main><div class="narrow">
  <div class="page-head" style="padding-left:0;padding-right:0"><h1>About</h1><div class="zh">关于我们</div></div>
  <div class="about-prose">
    <p>{e(intro)}</p>
    <p>Every story here begins with a person — a French illustrator in Chengdu, a Spanish potter in Jingdezhen, a German sound engineer in Chaoshan. We follow them through one small slice of a day and let the details do the talking: the steam, the noise, the crack in the porcelain.</p>
    <h2>Editorial first. Commerce second.</h2>
    <p>We are not a booking platform. We are a magazine that happens to be on the web. If a story makes you want to visit, good — but the story has to stand on its own first.</p>
    <h2>Bridge, don't translate.</h2>
    <p>We don't take a Chinese article and turn it into English. We rebuild the story for a reader who has never been here — with the context, the senses, and the humanity intact.</p>
    <h2>If you're actually travelling</h2>
    <p>The practical companion is <a href="{e(SISTER)}/">China Sorted ↗</a> — visa-free rules, payment setup, a budget calculator, a phrase card and a dietary card you can show in a restaurant. Sort the logistics there, then come back here to see what you're going to.</p>
  </div>
</div></main>'''
    return page("About", intro, body, canonical=BASE + "/about/")

# ---------- sitemap / robots ----------
def build_sitemap():
    urls = [(BASE + "/", stories[0]["date"], "1.0")]
    for s in stories:
        urls.append((BASE + "/stories/" + s["slug"] + "/", s["date"], "0.8"))
    for n in site["nav"]:
        urls.append((BASE + n["href"], stories[0]["date"], "0.5"))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, d, pri in urls:
        lines.append(f"  <url><loc>{e(loc)}</loc><lastmod>{d}</lastmod><priority>{pri}</priority></url>")
    lines.append("</urlset>")
    return "\n".join(lines)

def build_robots():
    return f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n"

# ---------- write ----------
def write(path, content):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def copy_static(src, dst):
    """Copy static files without deleting the destination (safe-delete friendly)."""
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        s = os.path.join(src, name)
        d = os.path.join(dst, name)
        if os.path.isdir(s):
            copy_static(s, d)
        else:
            shutil.copy2(s, d)

def main():
    os.makedirs(DIST, exist_ok=True)
    if os.path.exists(STATIC):
        copy_static(STATIC, os.path.join(DIST, "static"))
    # Owner-verification files (e.g. googleXXXX.html) dropped into
    # content/verification/ are copied to the site root on every build.
    verify_dir = os.path.join(CONTENT, "verification")
    if os.path.isdir(verify_dir):
        for name in sorted(os.listdir(verify_dir)):
            src = os.path.join(verify_dir, name)
            if os.path.isfile(src) and not name.startswith("."):
                shutil.copy2(src, os.path.join(DIST, name))

    write("index.html", build_home())
    write("about/index.html", build_about())
    write("a-day-in/index.html", list_page("A Day In", "一天", "One city, one person, one day. Follow a real morning, afternoon, or night from the inside.", "".join(card(s) for s in stories), "/a-day-in/"))
    write("scenes/index.html", list_page("Scene Library", "场景库", "Browse by the moment, not the map. Steam, making, night, quiet — the textures of a place.", "".join(card(s) for s in stories), "/scenes/"))
    people_items = "".join(
        f'<div class="person-card"><div class="name">{e(s["identity"].split(",")[0])}</div><div class="role">{e(s["city"])} · {e(s["scene"])}</div><p>{e(s["excerpt"])}</p></div>'
        for s in stories
    )
    write("people/index.html", list_page("People", "人物", "The people who let us see the China they live in.", people_items, "/people/"))
    for s in stories:
        write(f'stories/{s["slug"]}/index.html', build_story(s))
    write("sitemap.xml", build_sitemap())
    write("robots.txt", build_robots())

    print(f"Built {len(stories)} stories -> {DIST}")

if __name__ == "__main__":
    main()
