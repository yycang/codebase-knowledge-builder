#!/usr/bin/env python3
"""Diff a fresh codebase scan against a baseline index to surface stale docs.

Usage:
    python3 diff_codebase.py \
        --repo /path/to/repo \
        --baseline <docs-root>/indices/repository-index.json \
        --out <docs-root>/indices/repository-index.json \
        --docs-root <docs-root> \
        --report <docs-root>/indices/update-report.md

Outputs:
  - a fresh repository-index.json at --out (replaces baseline)
  - an index-diff.json next to --out listing added/removed items per category
  - a Markdown update report at --report (or stdout if omitted)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def slugify(value: str) -> str:
    value = value.strip().replace("\\", "/")
    value = re.sub(r'[<>:"|?*]+', "_", value)
    value = re.sub(r"\s+", "_", value)
    value = value.replace("/", "__")
    value = re.sub(r"_+", "_", value)
    return value.strip("_") or "unknown"


# ── key & doc-path helpers ──────────────────────────────────────────────────

def route_key(route: dict) -> str:
    methods = "-".join(sorted(m.upper() for m in route.get("methods", ["GET"])))
    return f"{methods} {route.get('route', '').strip('/')}"


def route_doc(route: dict) -> str:
    route_path = route.get("route", "/unknown").strip("/") or "root"
    methods = "-".join(route.get("methods", ["GET"])).lower()
    return f"backend/routes/{slugify(f'{methods}__{route_path}')}.md"


def model_key(model: dict) -> str:
    return f"{model.get('class', '')}@{model.get('file', '')}"


def model_doc(model: dict) -> str:
    return f"database/entities/{slugify(model.get('class', 'UnknownEntity'))}.md"


def page_doc(page: str) -> str:
    return f"frontend/pages/{slugify(page.rsplit('.', 1)[0])}.md"


def store_doc(store: str) -> str:
    return f"frontend/stores/{slugify(store)}.md"


def api_client_doc(client: str) -> str:
    return f"api-dependencies/clients/{slugify(client)}.md"


# ── diff logic ──────────────────────────────────────────────────────────────

def diff_lists_with_keys(old_items, new_items, key_fn, doc_fn):
    old_map = {key_fn(i): i for i in old_items}
    new_map = {key_fn(i): i for i in new_items}
    added = [{"item": new_map[k], "doc": doc_fn(new_map[k])} for k in new_map if k not in old_map]
    removed = [{"item": old_map[k], "doc": doc_fn(old_map[k])} for k in old_map if k not in new_map]
    return added, removed


def diff_string_lists(old_items, new_items, doc_fn=None):
    old_set = set(old_items)
    new_set = set(new_items)
    added_items = sorted(new_set - old_set)
    removed_items = sorted(old_set - new_set)
    if doc_fn:
        return (
            [{"item": i, "doc": doc_fn(i)} for i in added_items],
            [{"item": i, "doc": doc_fn(i)} for i in removed_items],
        )
    return (
        [{"item": i} for i in added_items],
        [{"item": i} for i in removed_items],
    )


def diff_index(old: dict, new: dict) -> dict:
    changes: dict[str, dict] = {}

    added_routes, removed_routes = diff_lists_with_keys(
        old.get("backend_routes", []), new.get("backend_routes", []), route_key, route_doc
    )
    changes["routes"] = {"added": added_routes, "removed": removed_routes}

    added_models, removed_models = diff_lists_with_keys(
        old.get("models", []), new.get("models", []), model_key, model_doc
    )
    changes["models"] = {"added": added_models, "removed": removed_models}

    added_pages, removed_pages = diff_string_lists(
        old.get("frontend_pages", []), new.get("frontend_pages", []), page_doc
    )
    changes["pages"] = {"added": added_pages, "removed": removed_pages}

    added_stores, removed_stores = diff_string_lists(
        old.get("frontend_stores", []), new.get("frontend_stores", []), store_doc
    )
    changes["stores"] = {"added": added_stores, "removed": removed_stores}

    added_clients, removed_clients = diff_string_lists(
        old.get("frontend_api_clients", []), new.get("frontend_api_clients", []), api_client_doc
    )
    changes["api_clients"] = {"added": added_clients, "removed": removed_clients}

    added_migs, removed_migs = diff_string_lists(
        old.get("migrations", []), new.get("migrations", [])
    )
    changes["migrations"] = {"added": added_migs, "removed": removed_migs}

    return changes


# ── report rendering ─────────────────────────────────────────────────────────

CATEGORY_LABELS_ZH = {
    "routes": "接口路由",
    "models": "数据模型",
    "pages": "前端页面",
    "stores": "状态管理",
    "api_clients": "API 客户端",
    "migrations": "数据库迁移",
}


def entry_label(cat: str, entry: dict) -> str:
    item = entry.get("item")
    if cat == "routes" and isinstance(item, dict):
        return route_key(item)
    if cat == "models" and isinstance(item, dict):
        return f"{item.get('class', '?')} ({item.get('file', '?')})"
    return str(item) if item else "?"


def render_markdown(changes: dict, docs_root: str) -> str:
    total_added = sum(len(v.get("added", [])) for v in changes.values())
    total_removed = sum(len(v.get("removed", [])) for v in changes.values())
    lines = [
        "# 知识库更新报告\n",
        f"扫描完成。新增条目：**{total_added}**，移除条目：**{total_removed}**\n",
    ]

    if total_added == 0 and total_removed == 0:
        lines.append("> 代码索引与现有知识库一致，无需更新。\n")
        return "\n".join(lines)

    for cat, items in changes.items():
        added = items.get("added", [])
        removed = items.get("removed", [])
        if not added and not removed:
            continue
        lines.append(f"\n## {CATEGORY_LABELS_ZH.get(cat, cat)}\n")
        if added:
            lines.append("### 新增（需要创建或填写文档）\n")
            for entry in added:
                doc = entry.get("doc", "")
                label = entry_label(cat, entry)
                lines.append(f"- [ ] `{label}`  →  `{docs_root}/{doc}`")
        if removed:
            lines.append("\n### 移除（对应文档可能已过时）\n")
            for entry in removed:
                doc = entry.get("doc", "")
                label = entry_label(cat, entry)
                lines.append(f"- [ ] `{label}`  →  `{docs_root}/{doc}`")

    lines.append(
        "\n---\n_由 diff_codebase.py 生成。请让 Claude 逐条处理上方 checklist，"
        "读取对应源码后填写或更新文档。_\n"
    )
    return "\n".join(lines)


# ── main ─────────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Diff a fresh codebase scan against a baseline index."
    )
    parser.add_argument("--repo", required=True, help="Repository path to scan")
    parser.add_argument(
        "--baseline", required=True, help="Path to existing repository-index.json"
    )
    parser.add_argument(
        "--out", required=True, help="Output path for the new repository-index.json"
    )
    parser.add_argument("--docs-root", required=True, help="Knowledge docs root directory")
    parser.add_argument("--report", help="Path to write the Markdown update report (default: stdout)")
    args = parser.parse_args()

    baseline_path = Path(args.baseline).resolve()
    if not baseline_path.exists():
        print(f"Baseline not found: {baseline_path}", file=sys.stderr)
        return 1

    old_index = json.loads(baseline_path.read_text(encoding="utf-8"))

    sys.path.insert(0, str(Path(__file__).parent))
    from scan_codebase import build_index  # type: ignore[import]

    repo = Path(args.repo).resolve()
    new_index = build_index(repo)

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(new_index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"New index written to {out_path}")

    changes = diff_index(old_index, new_index)

    diff_path = out_path.with_name("index-diff.json")
    diff_path.write_text(json.dumps(changes, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Diff written to {diff_path}")

    total_added = sum(len(v.get("added", [])) for v in changes.values())
    total_removed = sum(len(v.get("removed", [])) for v in changes.values())
    print(f"Summary: {total_added} added, {total_removed} removed")

    report_md = render_markdown(changes, args.docs_root)
    if args.report:
        report_path = Path(args.report).resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report_md, encoding="utf-8")
        print(f"Report written to {report_path}")
    else:
        print("\n" + report_md)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
