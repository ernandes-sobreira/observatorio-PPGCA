"""Prepare the published network snapshot from the checked-in public extracts."""
import csv
import json
from io import StringIO
from pathlib import Path
from zipfile import ZipFile
from incorporar_auditoria_bibliografica import acrescentar_csv, incorporar, linhas_extensao

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "dados-projetos-corrigidos.json"
EDGES = ROOT / "arestas-projetos.csv"
REPORT = "Equipe no relatório institucional fornecido"
with EDGES.open(newline="", encoding="utf-8-sig") as stream:
    edges = {(r["project"], r["actor_id"]): r for r in csv.DictReader(stream)
             if r["type"] == "Pesquisa"}

bibliography_file = ROOT / "revisao-bibliografica-2026-12-03.json"
bibliography = json.loads(bibliography_file.read_text(encoding="utf-8"))

projects = json.loads(PROJECTS.read_text(encoding="utf-8"))
new_actions = bibliography["acoesVerificadas"]
existing = {p["id"] for p in projects["extension"]}
projects["extension"].extend(p for p in new_actions if p["id"] not in existing)
EDGES.write_bytes(acrescentar_csv(EDGES.read_bytes(),
                  linhas_extensao(new_actions, EDGES.name), ("type", "project", "actor_id")))
for project in projects["research"]:
    audit = project.get("teamAudit") or {}
    if not audit.get("verified") or audit.get("sourceKind") != "document":
        continue
    evidence = project["membershipEvidence"]
    existing = {entry["key"] for entry in evidence}
    for person in audit["team"]:
        local_key = f'LOCAL:{project["id"]}:{person["key"]}'
        row = edges.get((project["id"], local_key))
        if local_key in existing or not row:
            continue
        if (row["source"], row["sourceDate"], row["hash"]) != (
            REPORT, audit["date"], audit["documentHash"]
        ):
            raise ValueError(f"Proveniência inconsistente em {project['id']}")
        evidence.append({
            "key": local_key, "name": person["name"], "role": person["role"],
            "source": REPORT, "sourceDate": audit["date"],
            "consultedDate": audit["consultedDate"], "url": None,
            "hash": audit["documentHash"],
        })

for kind, records in projects.items():
    for project in records:
        eligible = project.get("graphEligible") is not False
        if kind == "extension" and eligible and not project.get("teamAudit", {}).get("verified"):
            raise ValueError(f"Ficha de extensão pendente no grafo: {project['id']}")
        if eligible:
            supported = {entry["key"] for entry in project["membershipEvidence"]}
            missing = {person["key"] for person in project["graphPeople"]} - supported
            if missing:
                raise ValueError(f"Arestas sem evidência: {project['id']}: {sorted(missing)}")

PROJECTS.write_text(json.dumps(projects, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
author_path = ROOT / "auditoria-autorias.json"
author_audit = json.loads(author_path.read_text(encoding="utf-8"))
confirmed = {
    (row["articleId"], row["studentId"]): row for row in author_audit["resolvidos"]
    if row.get("evidence", "").startswith("Atribuição ao PPGCA confirmada")
}

def atualizar_autorias(payload):
    revision = payload["revision"]
    rows = payload["matches"]
    previous = [row for row in rows if row["quality"] == "exata"]
    for row in rows:
        verified = confirmed.get((row["articleId"], row["studentId"]))
        if verified:
            row.update(quality="exata", evidence=verified["evidence"])
    exact = [row for row in rows if row["quality"] == "exata"]
    old_ids = {row["articleId"] for row in previous}
    ids = {row["articleId"] for row in exact}
    revision.update(matches=rows, authorReview=author_audit["a_conferir"],
                    resolvedAuthorReview=author_audit["resolvidos"])
    revision["summary"].update(vinculos_resolvidos=len(author_audit["resolvidos"]),
                               vinculos_a_conferir=len(author_audit["a_conferir"]),
                               artigos_com_discentes=len(ids))
    payload["stats"].update(matchedArticlesExact=len(ids),
                            matchedStudentsExact=len({row["studentId"] for row in exact}),
                            probableMatches=sum(row["quality"] == "provável" for row in rows))
    for faculty in payload["faculty"]:
        key = faculty["key"]
        before = [row for row in previous if row["advisor"] == key]
        after = [row for row in exact if row["advisor"] == key]
        faculty["advisedStudentsPublished"] += len({row["studentId"] for row in after} - {row["studentId"] for row in before})
        faculty["advisedStudentPapers"] += len({row["articleId"] for row in after} - {row["articleId"] for row in before})
        faculty["advisorCoauthorPapers"] += len(
            {row["articleId"] for row in after if row["relation"] == "Orientador é coautor"}
            - {row["articleId"] for row in before if row["relation"] == "Orientador é coautor"}
        )
        faculty["articlesWithStudentsAsCoauthors"] += sum(
            article["id"] in ids - old_ids and key in article["faculty_keys"]
            for article in revision["articles"]
        )

for name in ("index.html", "observatorio-portatil.html"):
    page = ROOT / name
    before, marker, rest = page.read_text(encoding="utf-8").partition("const D=")
    line, newline, after = rest.partition("\n")
    if not marker or not line.endswith(";"):
        raise ValueError(f"Dados incorporados ausentes em {name}")
    payload = json.loads(line[:-1])
    incorporar(payload, bibliography)
    atualizar_autorias(payload)
    payload["revision"]["researchProjects"] = projects["research"]
    payload["revision"]["extensionProjects"] = projects["extension"]
    after = after.replace(
        "edges.push({person:k,project:p.id});",
        """const sources=(p.membershipEvidence||[]).filter(entry=>entry.key===k);
        if (!sources.length) throw new Error('Aresta sem evidência: '+p.id);
        const onlyListing=sources.every(entry=>entry.source==='Listagem individual pública');
        edges.push({person:k,project:p.id,onlyListing});""",
    ).replace(
        'stroke-width="1.5" opacity=".3" data-project-open',
        'stroke-width="1.5" stroke-dasharray="${e.onlyListing?\'5 4\':\'none\'}" opacity=".3" data-project-open',
    ).replace(
        'Cada traço significa uma participação documentada.',
        'Traços contínuos indicam ficha nominal ou relatório. Traços tracejados indicam participação em listagem individual.',
    )
    strategy = (ROOT / "scripts" / "resumo-estrategico.js").read_text(encoding="utf-8")
    marker_start = "// Resumo estratégico incorporado pelo build."
    marker_end = "// Fim do resumo estratégico incorporado pelo build."
    generated = marker_start + "\n" + strategy.rstrip() + "\n" + marker_end
    if marker_start in after and marker_end in after:
        before_generated, _, tail = after.partition(marker_start)
        _, _, remainder = tail.partition(marker_end)
        after = before_generated + generated + remainder
    else:
        before_render, trigger, remainder = after.rpartition("\nrender();")
        if not trigger:
            raise ValueError(f"Renderização final ausente em {name}")
        after = before_render + "\n" + generated + trigger + remainder
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page.write_text(before + marker + data + ";" + newline + after, encoding="utf-8")

bibliographic_rows = ROOT / "auditoria-artigos.json"
records = json.loads(bibliographic_rows.read_text(encoding="utf-8"))
article_ids = {a["doi"]: a["id"] for a in payload["revision"]["bibliographyRun"]["incorporados"]}
for article in bibliography["incorporados"]:
    if any(row["doi"].lower() == article["doi"] for row in records):
        continue
    records.append({"article_id": article_ids[article["doi"]], "doi": article["doi"],
                    "titulo": article["title"], "consulta": bibliography["data"],
                    "fonte": "Editora e Crossref", "url": article["source"], "tipo": "article"})
bibliographic_rows.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
article_csv = ROOT / "auditoria-artigos.csv"
with article_csv.open("w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)

network_file = ROOT / "auditoria-redes.json"
network_audit = json.loads(network_file.read_text(encoding="utf-8"))
network_audit["revisaoPublica20261203"] = bibliography["redes"]
network_file.write_text(json.dumps(network_audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
archive = ROOT / "dados-auditoria-ppgca.zip"
temporary = archive.with_suffix(".tmp")
with ZipFile(archive) as original, ZipFile(temporary, "w") as output:
    for entry in original.infolist():
        content = PROJECTS.read_bytes() if entry.filename == PROJECTS.name else original.read(entry)
        if entry.filename in {EDGES.name, article_csv.name, bibliographic_rows.name, bibliography_file.name, network_file.name}:
            content = (ROOT / entry.filename).read_bytes()
        if entry.filename in ("extensao_projetos.csv", "extensao_nos.csv", "extensao_arestas.csv"):
            unique = ("source", "target") if entry.filename == "extensao_arestas.csv" else ("id",)
            content = acrescentar_csv(content, linhas_extensao(new_actions, entry.filename), unique)
        if entry.filename == "indicadores.json":
            content = json.dumps(payload["revision"]["summary"], ensure_ascii=False, indent=2).encode()
        if entry.filename == "artigos.csv":
            ids_added = set(article_ids.values())
            rows_added = [
                {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                 for k, v in article.items()}
                for article in payload["articles"] if article["id"] in ids_added
            ]
            content = acrescentar_csv(content, rows_added, ("doi",))
        if entry.filename == author_path.name:
            content = author_path.read_bytes()
        elif entry.filename == "vinculos_discentes.csv":
            rows = csv.DictReader(StringIO(content.decode("utf-8-sig")))
            result = StringIO(newline="")
            writer = csv.DictWriter(result, rows.fieldnames)
            writer.writeheader()
            remaining = confirmed.copy()
            for row in rows:
                verified = remaining.pop((int(row["articleId"]), row["studentId"]), None)
                if verified:
                    row.update(quality="exata", evidence=verified["evidence"])
                writer.writerow(row)
            for verified in remaining.values():
                row = {field: verified.get(field, "") for field in rows.fieldnames}
                row["coadvisors"] = json.dumps(verified["coadvisors"], ensure_ascii=False)
                writer.writerow(row)
            content = result.getvalue().encode("utf-8-sig")
        output.writestr(entry, content)
    if bibliography_file.name not in original.namelist():
        output.write(bibliography_file, bibliography_file.name)
    if author_path.name not in original.namelist():
        output.write(author_path, author_path.name)
temporary.replace(archive)
