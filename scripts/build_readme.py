#!/usr/bin/env python3
"""Build README.md + data/ for awesome-hacker-houses from ../product_clean.csv.
Never edit README.md by hand: edit this script and re-run.
Usage: python3 scripts/build_readme.py
"""
import csv, json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC = os.path.join(os.path.dirname(REPO), "product_clean.csv")

LINKS = {"Web": "", "Guide": "", "Notion": "", "Gumroad": ""}  # fill after A3
CATS = {
    "Founders & Startups": ("🚀", 1), "AI": ("🤖", 2), "Crypto & Web3": ("⛓️", 3),
    "Pop-up Cities & Villages": ("🏝️", 4), "Deep Tech & Robotics": ("🦾", 5),
    "Coliving & Remote Work": ("🛏️", 6), "Students & Research": ("🎓", 7),
    "Bio & Longevity": ("🧬", 8), "Public Goods & Open Source": ("🌱", 9),
}
TYPE = {"permanente": "Permanent", "temporal/cohorte": "Cohort", "temporal/evento": "Event / pop-up"}
STATUS = {"activa": "", "desconocido": "status unverified", "cerrada": "closed"}
REGION_ORDER = ["Latin America", "Africa", "Asia", "Europe", "North America", "Oceania", "Global"]
PUBLIC = ["slug", "name", "description", "category", "type", "status", "city", "country", "region",
          "focus", "website", "apply_url", "cover_path", "cover_source", "source", "last_checked"]


def anchor(t):
    return re.sub(r"[^\w\s-]", "", t.lower(), flags=re.UNICODE).replace(" ", "-")


def esc(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def load():
    out = []
    for r in csv.DictReader(open(SRC, encoding="utf-8")):
        cover = f"assets/covers/{r['slug']}.jpg"
        has = os.path.exists(os.path.join(REPO, cover))
        out.append({
            "slug": r["slug"], "name": r["nombre"].strip(), "description": r["descripcion"].strip(),
            "category": r["categoria"], "type": TYPE.get(r["tipo"], r["tipo"]),
            "status": STATUS.get(r["estado"], r["estado"]), "city": r["ciudad"], "country": r["pais"],
            "region": r["region"], "focus": r["enfoque"], "website": r["web"],
            "apply_url": r["como_aplicar"], "cover_path": cover if has else "",
            "cover_source": r["cover_credito"] if has else "", "source": r["fuente"],
            "last_checked": r["verificado_el"],
        })
    out.sort(key=lambda x: (CATS[x["category"]][1], REGION_ORDER.index(x["region"]) if x["region"] in REGION_ORDER else 9, x["name"].lower()))
    return out


def main():
    items = load()
    n = len(items)
    floor = (n // 25) * 25
    name = f"{floor}+ Hacker Houses Around the World"
    reg = collections.Counter(i["region"] for i in items)
    typ = collections.Counter(i["type"] for i in items)
    countries = len({i["country"] for i in items if i["country"] and i["country"] != "Global"})
    covers = sum(1 for i in items if i["cover_path"])
    L = [f"# Awesome Hacker Houses: {name}", "",
         '<p align="center"><a href="https://awesome.re"><img src="https://awesome.re/badge.svg" alt="Awesome"></a></p>', "",
         f"> A curated, verified list of **{n} hacker houses, founder residencies and pop-up cities** where builders live and build together, "
         "from San Francisco and New York to Lima, Medellín, Buenos Aires, Lagos, Nairobi, Bengaluru, Seoul and Chiang Mai. "
         "Every entry has its official website, how to apply (when public), a public source and the date it was last checked.", "",
         f"**{n} houses** · **{countries} countries** · " + " · ".join(f"{k} {v}" for k, v in typ.most_common()) + ".", "",
         "**By region:** " + " · ".join(f"{r} {reg[r]}" for r in REGION_ORDER if reg[r]) + ".", "",
         f"**{covers}** entries with a cover image (the site's own og:image or a screenshot of its website), credited in "
         "[`assets/covers/SOURCES.md`](assets/covers/SOURCES.md). No personal data of organizers.", ""]
    live = {k: v for k, v in LINKS.items() if v}
    if live:
        L += [" · ".join(f"[{k}]({v})" for k, v in live.items()), ""]
    L += ["## Contents", ""]
    by = collections.OrderedDict((c, [i for i in items if i["category"] == c]) for c in sorted(CATS, key=lambda c: CATS[c][1]))
    for c, its in by.items():
        if its:
            t = f"{CATS[c][0]} {c}"
            L.append(f"- [{t}](#{anchor(t)}) ({len(its)})")
    L += ["- [Data](#data)", "- [Contributing](#contributing)", "- [License](#license)", ""]
    for c, its in by.items():
        if not its:
            continue
        L += [f"## {CATS[c][0]} {c}", "", "| House | Location | Type | Description | Apply |", "|---|---|---|---|:-:|"]
        for i in its:
            loc = ", ".join(x for x in [i["city"], i["country"]] if x and x != "Global") or "Global / itinerant"
            note = f" _({i['status']})_" if i["status"] else ""
            ap = f"[apply]({i['apply_url']})" if i["apply_url"] else "—"
            L.append(f"| [{esc(i['name'])}]({i['website']}){note} | {esc(loc)} | {i['type']} | {esc(i['description'])} | {ap} |")
        L.append("")
    L += ["## Data", "",
          f"- [`data/hacker_houses.csv`](data/hacker_houses.csv) and [`data/hacker_houses.json`](data/hacker_houses.json): {n} rows, columns `" + "`, `".join(PUBLIC) + "`.",
          "- Covers: `assets/covers/<slug>.jpg`.",
          "- Sources: public lists ([hackerhouses.org](https://hackerhouses.org/), [houses.vic.ceo](https://houses.vic.ceo/), [xyz.city](https://xyz.city/pop-up-villages)) plus each house's official site or event page. Sites that were down at check time are not listed.", "",
          "## Contributing", "", "Know a hacker house that is missing or closed? See [CONTRIBUTING.md](CONTRIBUTING.md).", "",
          "## License", "",
          "Data (`data/`) is licensed under [CC BY 4.0](LICENSE-DATA); code (`scripts/`) under [MIT](LICENSE-MIT). "
          "Descriptions and images belong to each listed house and are credited in [`assets/covers/SOURCES.md`](assets/covers/SOURCES.md).", "",
          "Made with 🖤 from Peru by [Ignacio Velasquez](https://theveller.dev)", ""]
    open(os.path.join(REPO, "README.md"), "w", encoding="utf-8").write("\n".join(L))
    os.makedirs(os.path.join(REPO, "data"), exist_ok=True)
    with open(os.path.join(REPO, "data", "hacker_houses.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, PUBLIC); w.writeheader(); w.writerows(items)
    json.dump(items, open(os.path.join(REPO, "data", "hacker_houses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    S = ["# Cover image sources", "", "Each cover is the house's own og:image or a screenshot of its public website, taken on the check date. Rights belong to each house; ask and we remove it.", "", "| Slug | House | Source |", "|---|---|---|"]
    S += [f"| {i['slug']} | [{esc(i['name'])}]({i['website']}) | {esc(i['cover_source'])} |" for i in items if i["cover_path"]]
    open(os.path.join(REPO, "assets", "covers", "SOURCES.md"), "w", encoding="utf-8").write("\n".join(S) + "\n")
    json.dump({"total": n, "name": name, "by_region": reg, "by_type": typ, "countries": countries, "covers": covers},
              open(os.path.join(REPO, "data", "COUNTS.json"), "w"), indent=1)
    print(name, n, dict(reg), dict(typ), countries, covers)


if __name__ == "__main__":
    main()
