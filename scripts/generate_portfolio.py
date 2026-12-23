"""Gera os cards públicos do perfil. Somente biblioteca padrão do Python."""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlencode
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets" / "portfolio"
OWNER = "lucasm-araujo"

# Curadoria editorial: títulos e descrições independem do README de cada projeto.
PROJECTS = [
    ("clipping_muzambinho", "Clipping Muzambinho", "AUTOMAÇÃO · ASCOM", "Coleta e monitoramento de notícias|institucionais.", "Python / SQLite / Web", "signal", "cyan", False),
    ("studyflex", "StudyFlex", "EDTECH · WEB", "Plataforma de estudos com questões,|flashcards e quizzes.", "Python / Django / Web", "book", "violet", False),
    ("gestao-iot", "GestãoIoT", "BACKEND · IoT", "Gestão de equipamentos e componentes.|Implementações Django e Spring Boot.", "Python / Django / Java / Spring", "network", "green", False),
    ("casefiles-database", "CaseFiles", "BANCO DE DADOS", "Modelagem relacional para gestão de|investigações fictícias.", "SQL / MySQL", "database", "amber", False),
    ("tecnico-informatica", "Técnico em Informática", "FORMAÇÃO · 2022–2024", "Sistemas, jogos, robótica e web.", "Acervo de projetos", "code", "cyan", True),
    ("projetos-integradores-tecnico", "Projetos Integradores", "FORMAÇÃO TÉCNICA", "Projetos integradores do técnico.", "Projetos acadêmicos", "layers", "violet", True),
    ("ciencia-da-computacao", "Ciência da Computação", "GRADUAÇÃO", "Disciplinas, algoritmos e aplicações.", "Acervo acadêmico", "code", "cyan", True),
    ("monitoria-aed-ii", "Monitoria AED II", "ENSINO · ALGORITMOS", "Exercícios e estruturas de dados.", "Materiais didáticos", "tree", "amber", True),
    ("esp-iot-projetos", "IoT & Embarcados", "PESQUISA · HARDWARE", "ESP, sensores e experimentos IoT.", "C / C++ / Arduino", "chip", "green", True),
    ("ia-visao-computacional", "IA & Visão Computacional", "PESQUISA · IA", "Visão computacional e aplicações.", "Python / YOLO", "scan", "violet", True),
    ("gestao-pecuaria", "Gestão da Pecuária", "CAMPUS INTELIGENTE · IFSULDEMINAS", "Software aplicado à gestão da pecuária em uso institucional.|Apresentação pública; código institucional restrito.", "", "lock", "green", False),
]

PALETTES = {
    "dark": dict(bg="#101822", secondary="#131F2D", border="#2C3C4E", fg="#F2F6FC", muted="#9EB1C7", faint="#768DA5", chip="#192B3D", cyan="#58CAEB", violet="#B9A1FA", green="#63D7A4", amber="#F1C47E"),
    "light": dict(bg="#FFFFFF", secondary="#F2F7FC", border="#D7E2ED", fg="#14253A", muted="#435A73", faint="#5A7088", chip="#E8F0F8", cyan="#00799E", violet="#7253B7", green="#177B56", amber="#986316"),
}
LANG = {"Python": "#3572A5", "Java": "#b07219", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "C": "#555555", "C++": "#f34b7d", "HTML": "#e34c26", "CSS": "#663399", "PHP": "#4F5D95", "SQL": "#e38c00", "PLpgSQL": "#336790", "Arduino": "#00a7b0", "Shell": "#89e051", "Jupyter Notebook": "#DA5B0B"}
ICONS = {
    "signal": '<path d="M4 24V12m8 12V7m8 17V3M3 27h20M4 6l8-3 8-3"/>',
    "book": '<rect x="3" y="4" width="19" height="20" rx="3"/><path d="M8 4v20m4-14h6m-6 5h6"/>',
    "network": '<rect x="9" y="2" width="7" height="7" rx="2"/><rect x="2" y="18" width="7" height="7" rx="2"/><rect x="18" y="18" width="7" height="7" rx="2"/><path d="M12.5 9v5m-7 4v-4h16v4"/>',
    "database": '<ellipse cx="13" cy="5.5" rx="10" ry="4"/><path d="M3 5.5v15c0 5 20 5 20 0v-15M3 13c0 5 20 5 20 0"/>',
    "code": '<path d="m9 6-7 7 7 7m8-14 7 7-7 7m-3-17-3 20"/>',
    "layers": '<path d="m13 2 11 6-11 6L2 8l11-6ZM2 13l11 6 11-6M2 18l11 6 11-6"/>',
    "tree": '<rect x="9" y="2" width="8" height="7" rx="2"/><rect x="1" y="18" width="8" height="7" rx="2"/><rect x="17" y="18" width="8" height="7" rx="2"/><path d="M13 9v4m-8 5v-5h16v5"/>',
    "chip": '<rect x="5" y="5" width="16" height="16" rx="3"/><rect x="10" y="10" width="6" height="6" rx="1"/><path d="M9 1v4m8-4v4M9 21v4m8-4v4M1 9h4m-4 8h4m16-8h4m-4 8h4"/>',
    "scan": '<path d="M2 9V2h7m8 0h7v7M2 17v7h7m8 0h7v-7"/><circle cx="13" cy="13" r="5"/><path d="M8 13h10"/>',
    "lock": '<rect x="4" y="11" width="18" height="14" rx="3"/><path d="M8 11V7a5 5 0 1 1 10 0v4M13 16v4"/>',
}


def request_json(url: str):
    """Consulta somente metadados públicos. Nenhum token pessoal é necessário."""
    token = os.getenv("GITHUB_TOKEN")
    auth = [{"Authorization": f"Bearer {token}"}, {}] if token else [{}]
    for i, extra in enumerate(auth):
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "lucas-portfolio", **extra}
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if i + 1 < len(auth) and exc.code in (401, 403, 404):
                continue
            raise


def get_metadata(name):
    if name == "gestao-pecuaria":
        # O card descreve somente a apresentação pública; nunca consulta código restrito.
        return {}, {}
    endpoint = f"https://api.github.com/repos/{OWNER}/{name}"
    repo = request_json(endpoint)
    if repo.get("private") or repo.get("visibility") == "private":
        raise RuntimeError(f"{name}: metadados privados não serão publicados.")
    langs = request_json(endpoint + "/languages") if repo.get("size", 0) > 0 else {}
    if repo.get("size", 0) > 0:
        query = urlencode({"sha": repo.get("default_branch", "main"), "per_page": 1})
        recent = request_json(endpoint + "/commits?" + query)
        if recent:
            repo["last_commit"] = recent[0].get("commit", {}).get("committer", {}).get("date", "")
    return repo, langs


def text(x, y, value, size, fill, weight=400, mono=False, anchor="start"):
    family = "ui-monospace, SFMono-Regular, Consolas, monospace" if mono else "system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(str(value))}</text>'


def render(project, repo, languages, theme):
    slug, title, category, description, stack, icon, color, compact = project
    p = PALETTES[theme]
    accent = p[color]
    restricted = slug == "gestao-pecuaria"
    w, h = (880, 138) if restricted else (432, 144 if compact else 206)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">',
        f'<title>{escape(title)}</title><desc>{escape(description.replace("|", " "))}</desc>',
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="15" fill="{p["bg"]}" stroke="{p["border"]}"/>',
        f'<rect x="1" y="20" width="3" height="{h-40}" rx="1.5" fill="{accent}"/>',
        text(20, 25, category, 11, accent, 650, True),
    ]
    icon_x = w - 62
    icon_y = 18 if compact or restricted else 24
    icon_size = 40 if compact or restricted else 44
    parts += [
        f'<rect x="{icon_x}" y="{icon_y}" width="{icon_size}" height="{icon_size}" rx="10" fill="{accent}" fill-opacity="0.10" stroke="{accent}" stroke-opacity="0.22"/>',
        f'<g transform="translate({icon_x+(icon_size-26)/2},{icon_y+(icon_size-26)/2})" stroke="{accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" fill="none">{ICONS[icon]}</g>',
        text(20, 54 if compact or restricted else 57, title, 20 if compact else 24, p["fg"], 650),
    ]
    y = 78 if compact or restricted else 86
    for line in description.split("|"):
        parts.append(text(20, y, line, 15, p["muted"]))
        y += 20

    if restricted:
        label = "CÓDIGO RESTRITO"
        parts += [
            f'<rect x="{w-206}" y="94" width="150" height="25" rx="6" fill="{accent}" fill-opacity="0.12"/>',
            text(w-131, 111, label, 11, accent, 600, True, "middle"),
            text(w-20, 119, "↗", 18, p["faint"], 500, anchor="end"),
        ]
    else:
        draft = (repo.get("size", 0) <= 1 and not languages)
        updated = (repo.get("last_commit") or "")[:10]
        if updated:
            yyyy, mm, dd = updated.split("-")
            updated = f"{dd}/{mm}/{yyyy[2:]}"
        segments = sorted(languages.items(), key=lambda item: -item[1])[:5]
        total = sum(v for _, v in languages.items())
        divider_y = h - 42
        parts += [
            f'<path d="M20 {divider_y}H{w-20}" stroke="{p["border"]}" stroke-width="1"/>',
            text(20, h-18, stack, 12, p["muted"], 500),
        ]
        footer = "Em organização" if draft else ("Commit " + updated if updated else "↗ Repositório")
        parts.append(text(w-20, h-18, footer, 11, accent if draft else p["faint"], 500, anchor="end"))
        # Barra de linguagens reais (apenas nos cards grandes; nunca inventa percentuais).
        if not compact and segments and total:
            x = 20
            y = h - 60
            width = w - 40
            for lang, count in segments:
                sw = width * count / total
                parts.append(f'<rect x="{x:.2f}" y="{y}" width="{sw:.2f}" height="5" rx="1.5" fill="{LANG.get(lang, accent)}"><title>{escape(lang)} {count/total:.1%}</title></rect>')
                x += sw
            if x < w-20:
                parts.append(f'<rect x="{x:.2f}" y="{y}" width="{w-20-x:.2f}" height="5" rx="1.5" fill="{p["faint"]}"/>')
            parts.append(text(20, y-8, f"GitHub · {segments[0][0]}", 11, p["faint"], mono=True))
        elif not compact and not draft:
            parts.append(text(20, h-54, f"git / {repo.get('default_branch', 'main')}", 11, p["faint"], mono=True))
    parts.append("</svg>\n")
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", type=Path, help="Usa metadados locais verificados para gerar os cards iniciais.")
    args = parser.parse_args()
    snapshot = {item["name"]: item for item in json.loads(args.snapshot.read_text())} if args.snapshot else None
    DEST.mkdir(parents=True, exist_ok=True)
    failures = []
    for project in PROJECTS:
        name = project[0]
        try:
            repo, languages = (snapshot.get(name, {}), {}) if snapshot is not None else get_metadata(name)
            if repo.get("private"):
                raise RuntimeError("Repositório privado")
            for theme in PALETTES:
                svg = render(project, repo, languages, theme)
                (DEST / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")
            print(f"OK: {name}")
        except Exception as exc:
            failures.append(name)
            # Preserva os cards existentes quando uma consulta falha.
            print(f"AVISO {name}: {type(exc).__name__} — cards anteriores mantidos.")
    if failures:
        raise SystemExit(f"Falha parcial: {', '.join(failures)}. Nenhuma atualização será publicada automaticamente.")


if __name__ == "__main__":
    main()
