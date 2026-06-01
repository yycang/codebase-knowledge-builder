#!/usr/bin/env python3
"""Create a knowledge-doc skeleton from a repository index."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ZH = {
    "generated": "由 repository-index.json 初始化生成。",
    "frontend_api_note": "仅代表前端调用侧证据。",
    "source_file": "来源文件",
    "framework": "框架线索",
    "purpose": "作用",
    "evidence_level": "证据等级",
    "route_confirmed": "已确认：路由注册来自扫描索引。",
    "business_meaning": "业务意义",
    "migration_changes": "变更内容",
    "page_goal": "页面目标",
    "state_responsibility": "状态职责",
    "api_dependency": "API 依赖",
    "responsibility": "职责",
    "todo": "待补充。",
    "file_count": "文件数量",
    "titles": {
        "repository_overview": "仓库总览",
        "architecture": "架构说明",
        "business_domains": "业务域拆解",
        "entrypoints": "入口与运行方式",
        "modules": "模块说明",
        "user_flows": "用户流程",
        "optimization": "优化机会",
        "backend": "后端文档",
        "schema": "数据结构总览",
        "frontend_entrypoints": "前端入口",
        "frontend_routes": "页面与路由",
        "components": "组件体系",
        "state_management": "状态管理",
        "frontend_api": "前端 API 依赖",
    },
}

EN = {
    "generated": "Initialized from repository-index.json.",
    "frontend_api_note": "Only represents frontend-side call evidence.",
    "source_file": "Source file",
    "framework": "Framework signal",
    "purpose": "Purpose",
    "evidence_level": "Evidence level",
    "route_confirmed": "Confirmed: route registration came from the scan index.",
    "business_meaning": "Business meaning",
    "migration_changes": "Migration changes",
    "page_goal": "Page goal",
    "state_responsibility": "State responsibility",
    "api_dependency": "API dependency",
    "responsibility": "Responsibility",
    "todo": "To be completed.",
    "file_count": "File count",
    "titles": {
        "repository_overview": "Repository Overview",
        "architecture": "Architecture",
        "business_domains": "Business Domains",
        "entrypoints": "Entrypoints And Runtime",
        "modules": "Module Notes",
        "user_flows": "User Flows",
        "optimization": "Optimization Opportunities",
        "backend": "Backend Documentation",
        "schema": "Schema Overview",
        "frontend_entrypoints": "Frontend Entrypoints",
        "frontend_routes": "Pages And Routes",
        "components": "Component System",
        "state_management": "State Management",
        "frontend_api": "Frontend API Dependencies",
    },
}


def write_if_missing(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def slugify(value: str) -> str:
    value = value.strip().replace("\\", "/")
    value = re.sub(r'[<>:"|?*]+', "_", value)
    value = re.sub(r"\s+", "_", value)
    value = value.replace("/", "__")
    value = re.sub(r"_+", "_", value)
    return value.strip("_") or "unknown"


def write_json_copy(docs_root: Path, rel: str, data) -> None:
    path = docs_root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_config(path: str | None) -> dict:
    if not path:
        return {}
    config_path = Path(path).expanduser()
    if not config_path.exists():
        return {}
    return json.loads(config_path.read_text(encoding="utf-8"))


def built_in_language(value: str | None) -> str:
    language = (value or "").strip().lower()
    if language in {"en", "eng", "english", "英文", "英语"}:
        return "en"
    return "zh"


def deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if value is None or value == "":
            continue
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def labels_for(language: str, custom_labels: dict | None = None) -> dict:
    labels = EN if built_in_language(language) == "en" else ZH
    if custom_labels:
        return deep_merge(labels, custom_labels)
    return labels


def doc(title: str, body: str) -> str:
    return f"# {title}\n\n{body}\n"


def configured_files(labels: dict) -> tuple[list[tuple[str, str]], list[tuple[str, str]], list[tuple[str, str]]]:
    generated = labels["generated"]
    api_body = f"{generated}\n\n{labels['frontend_api_note']}"
    common = [
        ("overview/repository-overview.md", doc(labels["titles"]["repository_overview"], generated)),
        ("overview/architecture.md", doc(labels["titles"]["architecture"], generated)),
        ("overview/business-domains.md", doc(labels["titles"]["business_domains"], generated)),
        ("overview/entrypoints.md", doc(labels["titles"]["entrypoints"], generated)),
        ("modules/README.md", doc(labels["titles"]["modules"], generated)),
        ("product/user-flows.md", doc(labels["titles"]["user_flows"], generated)),
        ("product/optimization-opportunities.md", doc(labels["titles"]["optimization"], generated)),
    ]
    backend = [
        ("backend/README.md", doc(labels["titles"]["backend"], generated)),
        ("database/schema-overview.md", doc(labels["titles"]["schema"], generated)),
    ]
    frontend = [
        ("frontend/entrypoints.md", doc(labels["titles"]["frontend_entrypoints"], generated)),
        ("frontend/routes.md", doc(labels["titles"]["frontend_routes"], generated)),
        ("frontend/components.md", doc(labels["titles"]["components"], generated)),
        ("frontend/state-management.md", doc(labels["titles"]["state_management"], generated)),
        ("api-dependencies/frontend-api-map.md", doc(labels["titles"]["frontend_api"], api_body)),
    ]
    return common, backend, frontend


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", required=True, help="Path to repository-index.json")
    parser.add_argument("--docs-root", required=True, help="Knowledge docs root directory")
    parser.add_argument("--config", help="Path to skill config.json")
    parser.add_argument("--language", help="Override documentation language for this run")
    args = parser.parse_args()

    index_path = Path(args.index).resolve()
    docs_root = Path(args.docs_root).resolve()
    index = json.loads(index_path.read_text(encoding="utf-8"))
    mode = index.get("documentation_mode", "general")
    config = load_config(args.config)
    language = args.language or config.get("knowledge_language") or "中文"
    labels = labels_for(language, config.get("document_labels"))
    common_files, backend_files, frontend_files = configured_files(labels)

    files = list(common_files)
    if mode in {"backend", "full-stack", "general"}:
        files.extend(backend_files)
    if mode in {"frontend", "full-stack", "general"}:
        files.extend(frontend_files)

    for rel, content in files:
        write_if_missing(docs_root / rel, content)

    write_json_copy(docs_root, "indices/repository-index.json", index)
    write_json_copy(docs_root, "indices/evidence-index.json", index.get("evidence_index", []))

    for domain in index.get("domains", []):
        name = domain.get("name", "unknown")
        write_if_missing(
            docs_root / "modules" / f"{slugify(name)}.md",
            (
                f"# {name}\n\n"
                f"{labels['file_count']}：{domain.get('file_count')}\n\n"
                f"## {labels['responsibility']}\n\n{labels['todo']}\n"
            ),
        )

    if mode in {"backend", "full-stack", "general"}:
        for route in index.get("backend_routes", []):
            route_path = route.get("route", "/unknown").strip("/") or "root"
            methods = "-".join(route.get("methods", ["GET"])).lower()
            slug = slugify(f"{methods}__{route_path}")
            write_if_missing(
                docs_root / "backend" / "routes" / f"{slug}.md",
                (
                    f"# {'/'.join(route.get('methods', ['GET']))} {route.get('route', '/unknown')}\n\n"
                    f"{labels['source_file']}：`{route.get('file')}`\n\n"
                    f"{labels['framework']}：`{route.get('framework', 'unknown')}`\n\n"
                    f"## {labels['purpose']}\n\n{labels['todo']}\n\n"
                    f"## {labels['evidence_level']}\n\n{labels['route_confirmed']}\n"
                ),
            )

        for model in index.get("models", []):
            name = model.get("class", "UnknownEntity")
            write_if_missing(
                docs_root / "database" / "entities" / f"{slugify(name)}.md",
                (
                    f"# {name}\n\n"
                    f"{labels['source_file']}：`{model.get('file')}`\n\n"
                    f"{labels['framework']}：`{model.get('framework', 'unknown')}`\n\n"
                    f"## {labels['business_meaning']}\n\n{labels['todo']}\n"
                ),
            )

        for migration in index.get("migrations", []):
            write_if_missing(
                docs_root / "database" / "migrations" / f"{slugify(migration)}.md",
                (
                    f"# {Path(migration).name}\n\n"
                    f"{labels['source_file']}：`{migration}`\n\n"
                    f"## {labels['migration_changes']}\n\n{labels['todo']}\n"
                ),
            )

    if mode in {"frontend", "full-stack", "general"}:
        for page in index.get("frontend_pages", []):
            slug = slugify(page.rsplit(".", 1)[0])
            write_if_missing(
                docs_root / "frontend" / "pages" / f"{slug}.md",
                (
                    f"# {Path(page).stem}\n\n"
                    f"{labels['source_file']}：`{page}`\n\n"
                    f"## {labels['page_goal']}\n\n{labels['todo']}\n"
                ),
            )

        for store in index.get("frontend_stores", []):
            write_if_missing(
                docs_root / "frontend" / "stores" / f"{slugify(store)}.md",
                (
                    f"# {Path(store).stem}\n\n"
                    f"{labels['source_file']}：`{store}`\n\n"
                    f"## {labels['state_responsibility']}\n\n{labels['todo']}\n"
                ),
            )

        for api_client in index.get("frontend_api_clients", []):
            write_if_missing(
                docs_root / "api-dependencies" / "clients" / f"{slugify(api_client)}.md",
                (
                    f"# {Path(api_client).stem}\n\n"
                    f"{labels['source_file']}：`{api_client}`\n\n"
                    f"## {labels['api_dependency']}\n\n{labels['todo']}\n"
                ),
            )

    print(f"Materialized docs under {docs_root} using language={language}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
