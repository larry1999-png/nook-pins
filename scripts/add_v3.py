"""Helper for writing v3 guide content into content/guides.json."""
import json
from pathlib import Path
F = Path(__file__).resolve().parent.parent / "content" / "guides.json"


def add(slug, path, seo_title, intro, checklist, ideas, faq, sizing=None):
    d = json.loads(F.read_text())
    g = next(x for x in d["guides"] if x["slug"] == slug)
    g.update(version=3, path=path, seo_title=seo_title, intro=intro, checklist=checklist,
             ideas=[dict(title=t, text=x, pexels_query=q, picks=[dict(name=n, amazon_query=a) for n, a in ps]) for t, x, q, ps in ideas],
             faq=[dict(q=q, a=a) for q, a in faq])
    if sizing:
        g["sizing"] = sizing
    F.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
