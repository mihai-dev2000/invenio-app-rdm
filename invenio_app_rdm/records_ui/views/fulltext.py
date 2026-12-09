# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Server-rendered full-text search."""

from flask import abort, current_app, g, render_template, request
from invenio_rdm_records.proxies import current_rdm_records_fulltext_service


def fulltext_search():
    """Render full-text results, re-authorized by the RDM service."""
    service = current_rdm_records_fulltext_service
    if not service.enabled:
        abort(404)

    q = request.args.get("q", "", type=str).strip()
    page = request.args.get("page", 1, type=int)
    size = request.args.get("size", 10, type=int)
    try:
        result = service.search(g.identity, q=q, page=page, size=size)
    except Exception:
        current_app.logger.exception("Full-text search failed")
        result = {"hits": [], "total": 0, "page": page, "size": size}
    return render_template(
        "invenio_app_rdm/records/fulltext_search.html",
        q=q,
        result=result,
    )
