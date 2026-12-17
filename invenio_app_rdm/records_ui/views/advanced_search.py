# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Advanced search mockup: metadata search with optional full-text search."""

from flask import abort, current_app, g, jsonify, render_template, request
from invenio_rdm_records.proxies import current_rdm_records_fulltext_service


def advanced_search():
    """Render the advanced search mockup page."""
    q = request.args.get("q", "", type=str).strip()
    sort = request.args.get("sort", "", type=str).strip()
    if not sort:
        sort = "bestmatch" if q else "newest"
    scope = request.args.get("scope", "metadata", type=str)
    if scope not in ("metadata", "fulltext", "all"):
        scope = "metadata"
    return render_template(
        "invenio_app_rdm/records/advanced_search.html",
        q=q,
        scope=scope,
        sort=sort,
    )


def advanced_fulltext_search():
    """Return full-text hits as JSON for the advanced search mockup."""
    service = current_rdm_records_fulltext_service
    if not service.enabled:
        abort(404)

    q = request.args.get("q", "", type=str).strip()
    page = request.args.get("page", 1, type=int)
    size = request.args.get("size", 50, type=int)
    all_versions = request.args.get("allversions", "false").lower() in (
        "1",
        "true",
        "yes",
    )
    try:
        result = service.search(
            g.identity,
            q=q,
            page=page,
            size=size,
            all_versions=all_versions,
        )
    except Exception:
        current_app.logger.exception("Full-text search failed")
        result = {
            "hits": [],
            "total": 0,
            "has_more": False,
            "page": page,
            "size": size,
        }
    return jsonify(result)
