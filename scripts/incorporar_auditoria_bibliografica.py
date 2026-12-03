"""Apply explicitly verified additions to the public bibliographic snapshot."""
from itertools import combinations


def incorporar(payload, audit):
    revision = payload["revision"]
    articles = payload["articles"]
    known = {a.get("doi", "").lower(): a["id"] for a in articles if a.get("doi")}
    faculty = {f["key"]: f for f in payload["faculty"]}
    for row in audit["incorporados"]:
        doi = row["doi"]
        if doi in known:
            continue
        keys = sorted(row["faculty_keys"])
        lines = sorted({line for k in keys for line in faculty[k]["lines2026"]})
        bridge = {tuple(faculty[k]["lines2026"]) for k in keys} >= {("I",), ("II",)}
        ident = max(a["id"] for a in articles) + 1
        record = {
            **{key: row[key] for key in ("title", "doi", "date", "authors", "journal", "faculty_keys")},
            "id": ident, "url": "https://doi.org/" + doi, "year": int(row["date"][:4]),
            "faculty": [faculty[k]["name"] for k in keys], "status": "C", "included": True,
            "countries": [], "institutions": [], "intUnemat": False, "intClass": "N",
            "identidade_alerta": False, "themesNew": [row["theme"]],
            "primaryTheme": row["theme"], "theme": row["theme"], "cloudTags": [],
            "lines_recalculadas": lines, "linesEvidence": lines,
            "ponte_estrita": bridge, "crossLineStrict": bridge, "legacyStudent": [],
            "note": row["evidence"], "origem": "Auditoria bibliográfica de " + audit["data"],
            "bibliographicReview": {"date": audit["data"], "source": "Editora e Crossref",
                                    "url": row["source"], "type": "article"},
        }
        articles.append(record)
        revision["articles"].append(record)
        known[doi] = ident
        for key in keys:
            faculty[key]["pub"] += 1
            year = "pub" + row["date"][:4]
            faculty[key][year] = faculty[key].get(year, 0) + 1
        for a, b in combinations(keys, 2):
            pair = next((p for p in payload["pairs"] if {p["a"], p["b"]} == {a, b}), None)
            if pair is None:
                pair = {"a": a, "b": b, "n": 0, "articles": [],
                        "withStudents": 0, "internationalWithStudents": 0}
                payload["pairs"].append(pair)
            pair["n"] += 1
            pair["articles"].append(ident)
        for journal in revision["journals"]:
            if row["issn"] in journal["issn"]:
                journal["article_ids"].append(ident)
                journal["n"] += 1
                break
    payload["stats"]["countArticles"] = sum(a["included"] for a in articles)
    revision["bibliographyRun"] = {
        **{k: audit[k] for k in ("data", "inicio", "resumo", "redes")},
        "incorporados": [{"id": known[a["doi"]], "title": a["title"], "doi": a["doi"]}
                         for a in audit["incorporados"]],
    }


def linhas_extensao(actions, filename):
    for action in actions:
        code = action["id"]
        if filename == "extensao_projetos.csv":
            import json
            yield {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                   for k, v in action.items()}
        if filename == "extensao_nos.csv":
            yield {"id": code, "label": action["title"], "type": "projeto", "year_cadastro": action["year"]}
        for actor, proof in zip(action["graphPeople"], action["membershipEvidence"], strict=True):
            source = {k: proof[k] for k in ("role", "sourceDate", "consultedDate", "url", "hash")}
            if filename == "extensao_nos.csv":
                yield {"id": actor["key"], "label": actor["name"], "type": "pessoa",
                       "categoria": actor["category"], "cadastro_ppgca": actor["program"]}
            elif filename == "extensao_arestas.csv":
                yield {**source, "source": actor["key"], "target": code, "relation": "participa"}
            elif filename == "arestas-projetos.csv":
                yield {**source, "source": proof["source"], "type": "Extensão", "project": code,
                       "actor_id": actor["key"], "person": actor["name"], "program": actor["program"],
                       "evidence_count": 1}


def acrescentar_csv(content, additions, unique):
    import csv
    from io import StringIO
    rows = csv.DictReader(StringIO(content.decode("utf-8-sig")))
    existing = list(rows)
    seen = {tuple(str(row[k]) for k in unique) for row in existing}
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, rows.fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(existing)
    for row in additions:
        key = tuple(str(row[k]) for k in unique)
        if key not in seen:
            writer.writerow(row)
            seen.add(key)
    return stream.getvalue().encode("utf-8-sig")
