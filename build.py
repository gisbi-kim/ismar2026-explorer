"""Rebuild the 2026 ISMAR main paper index from the public programme and awards."""
import argparse
import html
import time
import unicodedata
import json
import re
from collections import Counter
from pathlib import Path

import requests
from bs4 import BeautifulSoup


PROGRAMME = "https://www.ieeeismar.net/2026/papers/"
AWARDS = "https://www.ieeeismar.net/2026/awards/"
# Award citations with revised wording. Each match was checked against both
# bylines on Dec 27, 2026. Require the same programme ID and both title prefixes.
VARIANTS = {
    "Olfactory Context Cues": "1129",
    "Understanding Organizational Strategies": "1010",
    "Evaluating": "1017",
    "SemanticXR:": "1307",
    "DP-LENS:": "1574",
    "Comparing Pinch and Point Poses": "2157",
}


def load(url, saved):
    if saved:
        raw = saved.read_bytes()
    else:
        response = requests.get(url, timeout=45)
        response.raise_for_status()
        raw = response.content
    return BeautifulSoup(raw.decode("utf-8"), "html.parser")


def clean(text):
    return " ".join(text.split())


def value(node, selector):
    return clean(node.select_one(selector).get_text(" ", strip=True))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def programme(source):
    papers = {}
    for day in source.select(".paper-day"):
        number = int(re.search(r"(\d+) October 2026", value(day, ".paper-day-title"))[1])
        for slot in day.select(".paper-slot"):
            time = re.search(r"\d{2}:\d{2}–\d{2}:\d{2}", value(slot, ".slot-title"))[0]
            for session in slot.select(".paper-session"):
                heading = clean(session.select_one(".session-header").contents[0])
                code, name = heading.split(":", 1)
                room = value(session, ".session-room")
                require(re.fullmatch(r"PS\d+", code) and room and name.strip(), heading)
                for item in session.select(".paper-item"):
                    ident = value(item, ".paper-id")
                    title = value(item, ".paper-title")
                    authors = [a.strip() for a in value(item, ".paper-authors").split(",")]
                    require((ident.isdigit() or re.fullmatch(r"10\.1109/TVCG\.202[56]\.\d+", ident))
                            and ident not in papers and title and all(authors), ident)
                    papers[ident] = {
                        "id": ident,
                        "title": title,
                        "authors": authors,
                        "session": name.strip(),
                        "code": code,
                        "date": f"2026-10-{number:02d}",
                        "time": time,
                        "room": room,
                        "url": PROGRAMME + "#" + session["id"],
                    }
    require(Counter(p["code"] for p in papers.values()) ==
            {f"PS{i}": 4 for i in range(1, 55)}, "Review session coverage")
    require(Counter(p["date"] for p in papers.values()) ==
            {f"2026-10-0{i}": 72 for i in (7, 8, 9)}, "Review dates")
    require(len({p["title"].casefold() for p in papers.values()}) == 216, "Review titles")
    return papers


def add_awards(papers, source):
    by_title = {paper["title"]: paper for paper in papers.values()}
    for category, count, label in [
        ("best-paper-award", 8, "Best Paper Award"),
        ("best-paper-award-honorable-mention", 18, "Best Paper Honorable Mention"),
    ]:
        titles = source.select(f"#paper-awards-section #{category} .best-paper-title")
        require(len(titles) == count, category)
        for node in titles:
            title = clean(node.get_text(" ", strip=True))
            paper = by_title.get(title)
            if not paper:
                for prefix, ident in VARIANTS.items():
                    if title.startswith(prefix) and papers[ident]["title"].startswith(prefix):
                        paper = papers[ident]
                        break
                byline = clean(node.parent.get_text(" ", strip=True)).removeprefix(title)
                require(paper and paper["authors"][0] in byline, title)
            require("award" not in paper, title)
            paper["award"] = label


# Programme IDs with different titles in the IEEE catalogue. Each revised title
# was reviewed with its author list. Never infer a match from name overlap alone.
REVISED = {
    "1010": "10.1109/tvcg.2026.3747410",
    "1017": "10.1109/tvcg.2026.3747445",
    "1049": "10.1109/tvcg.2026.3747344",
    "1079": "10.1109/tvcg.2026.3747507",
    "1088": "10.1109/tvcg.2026.3748828",
    "1100": "10.1109/ismar70079.2026.00027",
    "1129": "10.1109/tvcg.2026.3747511",
    "1250": "10.1109/ismar70079.2026.00090",
    "1273": "10.1109/tvcg.2026.3747483",
    "1307": "10.1109/tvcg.2026.3747455",
    "1321": "10.1109/ismar70079.2026.00048",
    "1359": "10.1109/ismar70079.2026.00040",
    "1369": "10.1109/tvcg.2026.3747539",
    "1417": "10.1109/tvcg.2026.3747413",
    "1425": "10.1109/ismar70079.2026.00028",
    "1461": "10.1109/tvcg.2026.3747542",
    "1465": "10.1109/ismar70079.2026.00020",
    "1482": "10.1109/tvcg.2026.3747478",
    "1523": "10.1109/tvcg.2026.3747528",
    "1529": "10.1109/tvcg.2026.3747458",
    "1574": "10.1109/tvcg.2026.3750988",
    "1615": "10.1109/tvcg.2026.3747512",
    "1660": "10.1109/tvcg.2026.3747477",
    "1663": "10.1109/ismar70079.2026.00056",
    "1681": "10.1109/tvcg.2026.3747502",
    "1881": "10.1109/ismar70079.2026.00065",
    "1896": "10.1109/tvcg.2026.3747444",
    "1909": "10.1109/tvcg.2026.3747429",
    "1939": "10.1109/ismar70079.2026.00068",
    "1957": "10.1109/tvcg.2026.3747494",
    "1969": "10.1109/tvcg.2026.3747472",
    "2046": "10.1109/ismar70079.2026.00022",
    "2059": "10.1109/ismar70079.2026.00079",
    "2130": "10.1109/ismar70079.2026.00073",
    "2201": "10.1109/tvcg.2026.3747480",
    "2258": "10.1109/tvcg.2026.3747503",
    "2289": "10.1109/tvcg.2026.3747488"
}


def norm(value):
    return "".join(char for char in unicodedata.normalize("NFKD", html.unescape(value))
                   .casefold() if char.isalnum())


def crossref(query):
    """Retrieve bibliographic fields only. No abstracts or paper files."""
    params = {"filter": query, "rows": 300,
              "select": "title,DOI,volume,issue,author,container-title"}
    for delay in (8, 18, 40, 0):
        reply = requests.get("https://api.crossref.org/works", params=params, timeout=90,
                             headers={"User-Agent": "ISMAR-Explorer/1.0 (+https://github.com/gisbi-kim/ismar2026-explorer)"})
        if reply.ok:
            result = reply.json()["message"]
            require(result["total-results"] < 300, "Inspect Crossref result size")
            return result["items"]
        if reply.status_code not in (429, 502, 503, 504) or not delay:
            reply.raise_for_status()
        retry_after = reply.headers.get("Retry-After", "")
        time.sleep(max(delay, int(retry_after) if retry_after.isdigit() else 0))
    raise RuntimeError("Crossref catalogue unavailable")


def publications(papers):
    proceedings = "2026 IEEE International Symposium on Mixed and Augmented Reality (ISMAR)"
    conference = crossref("container-title:" + proceedings + ",type:proceedings-article,prefix:10.1109")
    time.sleep(2)
    november = crossref("issn:1077-2626,from-pub-date:2026-11-01,until-pub-date:2026-11-30")
    time.sleep(2)
    journal = crossref(",".join("doi:" + key.lower() for key in papers if key.startswith("10.")))
    return conference + november + journal


def attach(papers, catalogue):
    by_doi = {w["DOI"].lower(): w for w in catalogue if w.get("author") and w.get("title")}
    by_title = {norm(w["title"][0]): w for w in by_doi.values()}
    for key, paper in papers.items():
        if key.startswith("10."):
            record = by_doi[key.lower()]
            paper["id"] = "TVCG-" + key.split(".")[-1]
            paper["type"] = "TVCG journal presentation"
        else:
            if key in REVISED:
                record = by_doi[REVISED[key]]
                source = {norm(a.get("given", "") + " " + a.get("family", "")) for a in record["author"]}
                require(2 * len(source.intersection(map(norm, paper["authors"]))) >= len(source), key)
            else:
                record = by_title[norm(paper["title"])]
            if record["DOI"].lower().startswith("10.1109/ismar70079.2026."):
                paper["type"] = "ISMAR proceedings"
            else:
                require(record["DOI"].lower().startswith("10.1109/tvcg.") and
                        (record["volume"], record["issue"]) == ("32", "11"), key)
                paper["type"] = "TVCG special issue"
        paper["doi"] = record["DOI"].lower()
        labels = (clean(html.unescape(a["name"])) for author in record["author"]
                  for a in author.get("affiliation", []))
        paper["affiliations"] = list(dict.fromkeys(label for label in labels if label))
        require(paper["affiliations"], key)
    require(Counter(p["type"] for p in papers.values()) ==
            {"ISMAR proceedings": 78, "TVCG special issue": 120, "TVCG journal presentation": 18},
            "Check publication types")
    require(len({p["doi"] for p in papers.values()}) == 216, "Review repeated DOI")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--programme", type=Path, help="Previously saved programme HTML")
    cli.add_argument("--awards", type=Path, help="Previously saved awards HTML")
    cli.add_argument("--catalogue", type=Path, help="Combined Crossref list for an offline check")
    args = cli.parse_args()
    papers = programme(load(PROGRAMME, args.programme))
    add_awards(papers, load(AWARDS, args.awards))
    attach(papers, json.loads(args.catalogue.read_bytes()) if args.catalogue else publications(papers))
    data = json.dumps(list(papers.values()), ensure_ascii=False, indent=2) + "\n"
    require(not re.search(r"[\w.]+@[\w.-]+\.\w+|\.pdf\b|\ufffd", data, re.I), "Review unexpected metadata")
    Path(__file__).with_name("data.json").write_text(data, encoding="utf-8", newline="\n")
    print(len(papers), "papers,", sum(len(p["authors"]) for p in papers.values()),
          "author credits,", sum("award" in p for p in papers.values()), "award labels")


if __name__ == "__main__":
    main()
