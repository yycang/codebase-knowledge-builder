#!/usr/bin/env python3
"""Build lightweight repository and evidence indices for knowledge docs."""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
from pathlib import Path


SKIP_DIRS = {
    ".git",
    ".idea",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".pytest_cache",
    "target",
    "vendor",
    ".gradle",
    ".skill-staging",
    ".codex",
}

TEXT_SUFFIXES = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".java",
    ".kt",
    ".go",
    ".php",
    ".rb",
    ".cs",
    ".rs",
    ".xml",
    ".yml",
    ".yaml",
    ".json",
    ".toml",
    ".gradle",
    ".sql",
}

LANGUAGE_BY_SUFFIX = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".vue": "vue",
    ".java": "java",
    ".kt": "kotlin",
    ".go": "go",
    ".php": "php",
    ".rb": "ruby",
    ".cs": "csharp",
    ".rs": "rust",
}

MANIFESTS = {
    "pyproject.toml": ("python", None),
    "requirements.txt": ("python", None),
    "requirement.txt": ("python", None),
    "setup.py": ("python", None),
    "package.json": ("node", None),
    "go.mod": ("go", None),
    "pom.xml": ("java", None),
    "build.gradle": ("java", None),
    "build.gradle.kts": ("kotlin", None),
    "Cargo.toml": ("rust", None),
    "composer.json": ("php", None),
    "Gemfile": ("ruby", None),
}

FRONTEND_CONFIG_FILES = {
    "vite.config.js",
    "vite.config.ts",
    "next.config.js",
    "next.config.mjs",
    "next.config.ts",
    "nuxt.config.js",
    "nuxt.config.ts",
    "vue.config.js",
    "angular.json",
    "svelte.config.js",
}

FRONTEND_ROUTE_FILES = {
    "src/pages.json",
    "src/router/index.js",
    "src/router/index.ts",
    "src/routes/index.js",
    "src/routes/index.ts",
}

FRAMEWORK_PATTERNS = [
    ("python", "flask", "Blueprint("),
    ("python", "flask", "@app.route"),
    ("python", "flask", ".route("),
    ("python", "fastapi", "FastAPI("),
    ("python", "fastapi", "APIRouter("),
    ("python", "django", "urlpatterns"),
    ("python", "sqlalchemy", "db.Model"),
    ("python", "sqlalchemy", "__tablename__"),
    ("java", "spring", "@RestController"),
    ("java", "spring", "@Controller"),
    ("java", "spring", "@RequestMapping"),
    ("java", "spring", "@GetMapping"),
    ("java", "jpa", "@Entity"),
    ("java", "mybatis", "@Mapper"),
    ("go", "gin", "gin.Default("),
    ("go", "gin", "gin.New("),
    ("go", "echo", "echo.New("),
    ("go", "fiber", "fiber.New("),
    ("go", "chi", "chi.NewRouter("),
    ("go", "gorm", "gorm.Model"),
    ("node", "express", "express()"),
    ("node", "express", "Router()"),
    ("node", "nestjs", "@Controller("),
    ("node", "prisma", "schema.prisma"),
    ("node", "typeorm", "@Entity("),
    ("php", "laravel", "Route::"),
    ("ruby", "rails", "Rails.application.routes.draw"),
    ("csharp", "aspnet-core", "[ApiController]"),
    ("csharp", "aspnet-core", "[HttpGet"),
    ("rust", "axum", "Router::new"),
    ("rust", "actix-web", "App::new"),
    ("rust", "rocket", "#[get("),
]

ADAPTER_BY_FRAMEWORK = {
    "flask": "python",
    "fastapi": "python",
    "django": "python",
    "sqlalchemy": "python",
    "spring": "java",
    "jpa": "java",
    "mybatis": "java",
    "gin": "go",
    "echo": "go",
    "fiber": "go",
    "chi": "go",
    "gorm": "go",
    "express": "node",
    "nestjs": "node",
    "prisma": "node",
    "typeorm": "node",
    "laravel": "php-ruby-dotnet",
    "rails": "php-ruby-dotnet",
    "aspnet-core": "php-ruby-dotnet",
    "axum": "rust",
    "actix-web": "rust",
    "rocket": "rust",
}

PY_ROUTE_RE = re.compile(
    r"""@[\w\.]+\.route\(\s*['"](?P<route>[^'"]+)['"][^)]*methods\s*=\s*\[(?P<methods>[^\]]+)\]""",
    re.MULTILINE,
)
JAVA_ROUTE_RE = re.compile(
    r"""@(?P<method>GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping|RequestMapping)\s*(?:\(\s*(?:value\s*=\s*)?["'](?P<route>[^"']+)["'])?"""
)
GO_ROUTE_RE = re.compile(
    r"""\.(?P<method>GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS|Get|Post|Put|Delete|Patch)\(\s*["'](?P<route>[^"']+)["']"""
)
JS_ROUTE_RE = re.compile(
    r"""\.(?P<method>get|post|put|delete|patch|all)\(\s*["'`](?P<route>[^"'`]+)["'`]"""
)
PHP_ROUTE_RE = re.compile(
    r"""Route::(?P<method>get|post|put|delete|patch|any)\(\s*["'](?P<route>[^"']+)["']"""
)
RUBY_ROUTE_RE = re.compile(
    r"""(?P<method>get|post|put|patch|delete)\s+["'](?P<route>[^"']+)["']"""
)
CS_ROUTE_RE = re.compile(
    r"""\[(?P<method>HttpGet|HttpPost|HttpPut|HttpDelete|HttpPatch)(?:\(\s*["'](?P<route>[^"']+)["']\s*\))?"""
)
RUST_ROUTE_RE = re.compile(
    r"""#\[(?P<method>get|post|put|delete|patch)\(\s*["'](?P<route>[^"']+)["']"""
)


def iter_files(repo: Path):
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for file_name in files:
            if file_name in {".DS_Store"}:
                continue
            yield Path(root) / file_name


def safe_read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def add_unique(items: list, item):
    if item not in items:
        items.append(item)


def evidence(object_type, name, file, pattern, framework=None, confidence="confirmed", line=None, notes=None):
    return {
        "object_type": object_type,
        "name": name,
        "file": str(file),
        "line": line,
        "pattern": pattern,
        "framework": framework,
        "confidence": confidence,
        "notes": notes,
    }


def detect_languages(files: list[Path], rels: set[str]) -> list[str]:
    languages = set()
    for rel in rels:
        manifest = Path(rel).name
        if manifest in MANIFESTS:
            languages.add(MANIFESTS[manifest][0])
    for file in files:
        lang = LANGUAGE_BY_SUFFIX.get(file.suffix.lower())
        if lang:
            languages.add(lang)
    return sorted(languages)


def detect_frameworks(repo: Path, files: list[Path], rels: set[str]) -> list[str]:
    frameworks = set()
    package_text = safe_read(repo / "package.json") if (repo / "package.json").exists() else ""

    package_checks = {
        "react": "react" in package_text,
        "next.js": "next" in package_text or (bool(package_text) and any(r.startswith("app/") for r in rels)),
        "vue": "vue" in package_text or any(r.endswith(".vue") for r in rels),
        "nuxt": "nuxt" in package_text,
        "vite": "vite" in package_text or bool(rels & {"vite.config.js", "vite.config.ts"}),
        "uni-app": "@dcloudio/uni-app" in package_text or "src/pages.json" in rels,
        "angular": "@angular/core" in package_text or "angular.json" in rels,
        "svelte": "svelte" in package_text or "svelte.config.js" in rels,
        "prisma": "prisma/schema.prisma" in rels,
        "rails": "config/routes.rb" in rels,
        "laravel": "artisan" in rels or "routes/api.php" in rels or "routes/web.php" in rels,
        "aspnet-core": any(r.endswith(".csproj") for r in rels),
        "rust": "Cargo.toml" in rels,
    }
    frameworks.update(name for name, detected in package_checks.items() if detected)

    for file in files:
        rel = str(file.relative_to(repo))
        if file.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = safe_read(file)
        for _lang, framework, pattern in FRAMEWORK_PATTERNS:
            if pattern in text or pattern == Path(rel).name:
                frameworks.add(framework)
    return sorted(frameworks)


def adapter_candidates(frameworks: list[str], languages: list[str]) -> list[str]:
    adapters = set()
    for framework in frameworks:
        adapter = ADAPTER_BY_FRAMEWORK.get(framework)
        if adapter:
            adapters.add(adapter)
    for lang in languages:
        if lang in {"python", "java", "go", "node", "rust"}:
            adapters.add(lang)
        elif lang in {"javascript", "typescript"}:
            adapters.add("node")
        elif lang in {"php", "ruby", "csharp"}:
            adapters.add("php-ruby-dotnet")
    return sorted(adapters)


def infer_domains(repo: Path, files: list[Path]) -> list[dict]:
    counts: dict[str, int] = {}
    domain_roots = {
        "app",
        "src",
        "internal",
        "pkg",
        "cmd",
        "lib",
        "server",
        "services",
        "modules",
        "packages",
    }
    for file in files:
        parts = file.relative_to(repo).parts
        if len(parts) < 2:
            continue
        if parts[0] in domain_roots:
            domain = parts[1] if parts[0] != "cmd" else f"cmd/{parts[1]}"
            counts[domain] = counts.get(domain, 0) + 1
    return [
        {"name": name, "file_count": count}
        for name, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]


def extract_python_routes(path: Path, text: str) -> list[dict]:
    routes = []
    for match in PY_ROUTE_RE.finditer(text):
        methods = [m.strip().strip("'\"") for m in match.group("methods").split(",") if m.strip()]
        routes.append({"file": str(path), "route": match.group("route"), "methods": methods or ["GET"], "framework": "flask"})
    return routes


def extract_regex_routes(path: Path, text: str, regex: re.Pattern, framework: str, method_map=None) -> list[dict]:
    routes = []
    for match in regex.finditer(text):
        method = match.group("method")
        route = match.groupdict().get("route") or ""
        if method_map:
            method = method_map.get(method, method)
        routes.append({"file": str(path), "route": route or "<controller-level>", "methods": [method.upper()], "framework": framework})
    return routes


def extract_routes(rel: str, suffix: str, text: str) -> list[dict]:
    path = Path(rel)
    routes: list[dict] = []
    if suffix == ".py":
        routes.extend(extract_python_routes(path, text))
    if suffix in {".java", ".kt"}:
        routes.extend(extract_regex_routes(path, text, JAVA_ROUTE_RE, "spring", {
            "GetMapping": "GET",
            "PostMapping": "POST",
            "PutMapping": "PUT",
            "DeleteMapping": "DELETE",
            "PatchMapping": "PATCH",
            "RequestMapping": "ANY",
        }))
    if suffix == ".go":
        routes.extend(extract_regex_routes(path, text, GO_ROUTE_RE, "go"))
    if suffix in {".js", ".jsx", ".ts", ".tsx"}:
        routes.extend(extract_regex_routes(path, text, JS_ROUTE_RE, "node"))
    if suffix == ".php":
        routes.extend(extract_regex_routes(path, text, PHP_ROUTE_RE, "laravel"))
    if suffix == ".rb":
        routes.extend(extract_regex_routes(path, text, RUBY_ROUTE_RE, "rails"))
    if suffix == ".cs":
        routes.extend(extract_regex_routes(path, text, CS_ROUTE_RE, "aspnet-core", {
            "HttpGet": "GET",
            "HttpPost": "POST",
            "HttpPut": "PUT",
            "HttpDelete": "DELETE",
            "HttpPatch": "PATCH",
        }))
    if suffix == ".rs":
        routes.extend(extract_regex_routes(path, text, RUST_ROUTE_RE, "rust"))
    return routes


def extract_python_models(path: Path, text: str) -> list[dict]:
    candidates = []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return candidates
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            bases = []
            for base in node.bases:
                if isinstance(base, ast.Name):
                    bases.append(base.id)
                elif isinstance(base, ast.Attribute):
                    bases.append(base.attr)
            if any(name in {"Model", "Base"} for name in bases) or "__tablename__" in ast.get_source_segment(text, node) or "":
                candidates.append({"file": str(path), "class": node.name, "framework": "python-orm"})
    return candidates


def extract_entity_candidates(rel: str, suffix: str, text: str) -> list[dict]:
    path = Path(rel)
    entities = []
    if suffix == ".py":
        entities.extend(extract_python_models(path, text))
    if suffix in {".java", ".kt"} and ("@Entity" in text or "@Table" in text):
        for match in re.finditer(r"\b(class|data class)\s+(\w+)", text):
            entities.append({"file": rel, "class": match.group(2), "framework": "jpa"})
    if suffix == ".go" and ("gorm.Model" in text or "`gorm:" in text or "`json:" in text):
        for match in re.finditer(r"type\s+(\w+)\s+struct\s*\{", text):
            entities.append({"file": rel, "class": match.group(1), "framework": "go-struct"})
    if suffix in {".ts", ".tsx", ".js"} and ("@Entity(" in text or "model " in text):
        for match in re.finditer(r"class\s+(\w+)", text):
            entities.append({"file": rel, "class": match.group(1), "framework": "node-orm"})
    if suffix == ".php" and ("extends Model" in text or "use HasFactory" in text):
        for match in re.finditer(r"class\s+(\w+)", text):
            entities.append({"file": rel, "class": match.group(1), "framework": "laravel-model"})
    if suffix == ".rb" and "ApplicationRecord" in text:
        for match in re.finditer(r"class\s+(\w+)", text):
            entities.append({"file": rel, "class": match.group(1), "framework": "rails-model"})
    if suffix == ".cs" and ("DbSet<" in text or "[Table(" in text):
        for match in re.finditer(r"class\s+(\w+)", text):
            entities.append({"file": rel, "class": match.group(1), "framework": "entity-framework"})
    return entities


def is_migration(rel: str, suffix: str) -> bool:
    lowered = rel.lower()
    return (
        lowered.startswith("migrations/versions/")
        or "/migrations/" in lowered
        or lowered.startswith("db/migrate/")
        or lowered.startswith("database/migrations/")
        or "db/migration" in lowered
        or lowered.endswith(".sql") and ("migration" in lowered or "migrate" in lowered)
    )


def is_frontend_route_file(rel: str) -> bool:
    file_name = Path(rel).name
    if rel in FRONTEND_ROUTE_FILES or file_name in FRONTEND_CONFIG_FILES:
        return True
    if rel.startswith("src/router/") or rel.startswith("src/routes/"):
        return rel.endswith((".js", ".jsx", ".ts", ".tsx", ".vue"))
    if rel.startswith("app/"):
        return file_name in {"page.js", "page.jsx", "page.ts", "page.tsx", "layout.js", "layout.jsx", "layout.ts", "layout.tsx"}
    if rel.startswith("pages/"):
        return rel.endswith((".vue", ".jsx", ".tsx", ".js", ".ts")) and not file_name.startswith("_")
    return False


def is_frontend_page_file(rel: str) -> bool:
    file_name = Path(rel).name
    if rel in {"src/App.vue", "src/App.jsx", "src/App.tsx", "src/app.vue", "app.vue"}:
        return True
    if any(part in rel for part in ("/components/", "/component/", "/uni_modules/")):
        return False
    if rel.startswith("app/"):
        return file_name in {"page.js", "page.jsx", "page.ts", "page.tsx"}
    if rel.startswith("pages/"):
        return rel.endswith((".vue", ".jsx", ".tsx", ".js", ".ts")) and not file_name.startswith("_")
    if rel.startswith(("src/pages/", "src/views/", "src/pages-extend/", "src/pages-aux/", "src/pages-supply/", "src/pages-activity/")):
        return rel.endswith((".vue", ".jsx", ".tsx"))
    return False


def is_frontend_store_file(rel: str, text: str | None = None) -> bool:
    path_hint = any(part in rel for part in ("/store/", "/stores/", "/redux/", "/state/"))
    if path_hint and rel.endswith((".js", ".jsx", ".ts", ".tsx", ".vue")):
        return True
    if not text:
        return False
    return any(hint in text for hint in ("defineStore(", "configureStore(", "createSlice(", "zustand"))


def is_frontend_api_file(rel: str, text: str | None = None) -> bool:
    path_hint = any(part in rel for part in ("/api/", "/apis/", "/request/", "/http"))
    if path_hint and rel.endswith((".js", ".jsx", ".ts", ".tsx", ".vue")):
        return True
    if not text:
        return False
    return any(hint in text for hint in ("axios.create", "uni.request", "fetch(")) and any(part in rel for part in ("/service/", "/services/", "/api", "/utils/"))


def build_index(repo: Path) -> dict:
    files = list(iter_files(repo))
    rel_files = [str(f.relative_to(repo)) for f in files]
    rels = set(rel_files)
    languages = detect_languages(files, rels)
    frameworks = detect_frameworks(repo, files, rels)
    evidence_records = []

    index: dict[str, object] = {
        "repo": str(repo),
        "languages": languages,
        "frameworks": frameworks,
        "adapter_candidates": adapter_candidates(frameworks, languages),
        "project_types": [],
        "documentation_mode": "general",
        "top_level_files": sorted([f for f in rel_files if "/" not in f][:60]),
        "domains": infer_domains(repo, files),
        "entrypoints": [],
        "backend_routes": [],
        "backend_modules": [],
        "models": [],
        "migrations": [],
        "frontend_route_configs": [],
        "frontend_pages": [],
        "frontend_components": [],
        "frontend_stores": [],
        "frontend_api_clients": [],
        "templates": [],
        "tests": [],
        "evidence_index": [],
    }

    for rel in rel_files:
        name = Path(rel).name
        if name in MANIFESTS:
            index["entrypoints"].append({"kind": "manifest", "file": rel})
            evidence_records.append(evidence("entrypoint", name, rel, "manifest", confidence="confirmed"))
        if rel in {"main.go", "cmd/main.go", "src/main.rs", "src/main.ts", "src/main.js", "Program.cs", "autoapp.py", "manage.py", "artisan"}:
            index["entrypoints"].append({"kind": "app", "file": rel})
            evidence_records.append(evidence("entrypoint", name, rel, "known-entrypoint", confidence="confirmed"))

    for file in files:
        rel = str(file.relative_to(repo))
        suffix = file.suffix.lower()

        if rel.startswith(("tests/", "test/", "__tests__/")) or rel.endswith(("_test.go", "Test.java", ".spec.ts", ".test.ts", ".spec.js", ".test.js")):
            index["tests"].append(rel)

        if is_migration(rel, suffix):
            index["migrations"].append(rel)
            evidence_records.append(evidence("migration", Path(rel).name, rel, "migration-path", confidence="confirmed"))

        if "templates/" in rel and suffix in {".html", ".jinja", ".j2"}:
            index["templates"].append(rel)

        if is_frontend_route_file(rel):
            index["frontend_route_configs"].append(rel)
            evidence_records.append(evidence("page", rel, rel, "frontend-route-config", framework="frontend", confidence="confirmed"))

        if is_frontend_page_file(rel):
            index["frontend_pages"].append(rel)
            evidence_records.append(evidence("page", rel, rel, "frontend-page-path", framework="frontend", confidence="confirmed"))

        if any(part in rel for part in ("/components/", "/component/")) and suffix in {".vue", ".jsx", ".tsx"}:
            index["frontend_components"].append(rel)

        text: str | None = None
        if suffix in TEXT_SUFFIXES:
            text = safe_read(file)

        if is_frontend_store_file(rel, text):
            index["frontend_stores"].append(rel)
            evidence_records.append(evidence("store", rel, rel, "frontend-store", framework="frontend", confidence="inferred"))

        if is_frontend_api_file(rel, text):
            index["frontend_api_clients"].append(rel)
            evidence_records.append(evidence("api_client", rel, rel, "frontend-api-client", framework="frontend", confidence="inferred"))

        if not text:
            continue

        routes = extract_routes(rel, suffix, text)
        if routes:
            index["backend_modules"].append({"file": rel, "framework": routes[0].get("framework")})
            index["backend_routes"].extend(routes)
            for route in routes:
                evidence_records.append(evidence("route", f"{'/'.join(route['methods'])} {route['route']}", rel, "route-registration", framework=route.get("framework"), confidence="confirmed"))

        entities = extract_entity_candidates(rel, suffix, text)
        if entities:
            index["models"].extend(entities)
            for entity in entities:
                evidence_records.append(evidence("entity", entity.get("class", rel), rel, "entity-candidate", framework=entity.get("framework"), confidence="inferred"))

    for key in (
        "backend_modules",
        "migrations",
        "frontend_route_configs",
        "frontend_pages",
        "frontend_components",
        "frontend_stores",
        "frontend_api_clients",
        "templates",
        "tests",
    ):
        seen = set()
        deduped = []
        for item in index[key]:
            marker = json.dumps(item, ensure_ascii=False, sort_keys=True) if isinstance(item, dict) else item
            if marker not in seen:
                seen.add(marker)
                deduped.append(item)
        index[key] = sorted(deduped, key=lambda item: json.dumps(item, ensure_ascii=False) if isinstance(item, dict) else item)

    has_frontend = bool(index["frontend_pages"] or index["frontend_route_configs"] or any(f in frameworks for f in {"react", "next.js", "vue", "nuxt", "vite", "uni-app", "angular", "svelte"}))
    has_backend = bool(index["backend_routes"] or index["backend_modules"] or index["models"] or index["migrations"])
    if has_frontend and has_backend:
        mode = "full-stack"
    elif has_frontend:
        mode = "frontend"
    elif has_backend:
        mode = "backend"
    else:
        mode = "general"
    index["documentation_mode"] = mode

    project_types = set(languages)
    if has_frontend:
        project_types.add("frontend")
    if has_backend:
        project_types.add("backend")
    if index["migrations"]:
        project_types.add("database-migrations")
    index["project_types"] = sorted(project_types)
    index["evidence_index"] = evidence_records
    return index


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="Repository path to scan")
    parser.add_argument("--out", required=True, help="Output repository index JSON path")
    parser.add_argument("--evidence-out", help="Optional separate evidence index JSON path")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    index = build_index(repo)
    evidence_records = index.get("evidence_index", [])
    out.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.evidence_out:
        evidence_out = Path(args.evidence_out).resolve()
        evidence_out.parent.mkdir(parents=True, exist_ok=True)
        evidence_out.write_text(json.dumps(evidence_records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote index to {out}")
    if args.evidence_out:
        print(f"Wrote evidence index to {args.evidence_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
