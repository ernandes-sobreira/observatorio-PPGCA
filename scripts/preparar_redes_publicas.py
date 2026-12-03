"""Prepare the published network snapshot from the checked-in public extracts."""
import csv
import json
from io import StringIO
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "dados-projetos-corrigidos.json"
EDGES = ROOT / "arestas-projetos.csv"
REPORT = "Equipe no relatório institucional fornecido"
with EDGES.open(newline="", encoding="utf-8") as stream:
    edges = {(r["project"], r["actor_id"]): r for r in csv.DictReader(stream)
             if r["type"] == "Pesquisa"}

projects = json.loads(PROJECTS.read_text(encoding="utf-8"))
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
    if marker_start not in after:
        before_render, trigger, remainder = after.rpartition("\nrender();")
        if not trigger:
            raise ValueError(f"Renderização final ausente em {name}")
        after = before_render + "\n" + marker_start + "\n" + strategy + trigger + remainder
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page.write_text(before + marker + data + ";" + newline + after, encoding="utf-8")

archive = ROOT / "dados-auditoria-ppgca.zip"
temporary = archive.with_suffix(".tmp")
with ZipFile(archive) as original, ZipFile(temporary, "w") as output:
    for entry in original.infolist():
        content = PROJECTS.read_bytes() if entry.filename == PROJECTS.name else original.read(entry)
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
    if author_path.name not in original.namelist():
        output.write(author_path, author_path.name)
temporary.replace(archive)
