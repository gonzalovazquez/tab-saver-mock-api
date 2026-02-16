#!/usr/bin/env python3
"""
Tab Manager Mock API
Modern Flask API for testing iOS app

Setup:
  uv init
  uv venv
  source .venv/bin/activate
  uv add flask flask-cors
  python api.py
"""

from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ============================================================
# IN-MEMORY DATA STORAGE
# ============================================================

tabs_db = {}
tags_db = {}
tab_tags_db = {}  # tab_id -> [tag_ids]
next_tab_id = 1
next_tag_id = 1


# ============================================================
# HELPER FUNCTIONS
# ============================================================


def get_next_tab_id():
    """Generate next tab ID"""
    global next_tab_id
    tab_id = next_tab_id
    next_tab_id += 1
    return tab_id


def get_next_tag_id():
    """Generate next tag ID"""
    global next_tag_id
    tag_id = next_tag_id
    next_tag_id += 1
    return tag_id


def tab_to_dict(tab_id, tab_data):
    """Convert tab data to API response format"""
    return {
        "id": tab_id,
        "url": tab_data["url"],
        "title": tab_data["title"],
        "notes": tab_data.get("notes"),
        "saved_at": tab_data["saved_at"],
        "is_archived": tab_data.get("is_archived", 0),
    }


def tab_to_dict_with_tags(tab_id, tab_data):
    """Convert tab data to API response format WITH tags"""
    tab = tab_to_dict(tab_id, tab_data)

    # Get tags for this tab
    tags = []
    if tab_id in tab_tags_db:
        for tag_id in tab_tags_db[tab_id]:
            if tag_id in tags_db:
                tags.append(tags_db[tag_id]["name"])

    tab["tags"] = tags
    return tab


def get_tabs_by_tag(tag_name):
    """Get all tabs that have a specific tag"""
    # Find the tag ID by name
    tag_id = None
    for tid, tdata in tags_db.items():
        if tdata["name"].lower() == tag_name.lower():
            tag_id = tid
            break

    if tag_id is None:
        return []

    # Find all tabs with this tag
    results = []
    for tab_id, tag_ids in tab_tags_db.items():
        if tag_id in tag_ids and tab_id in tabs_db:
            results.append(tab_to_dict_with_tags(tab_id, tabs_db[tab_id]))

    return results


# ============================================================
# SEED DATA - Pre-loaded tabs for testing
# ============================================================


def seed_data():
    """Create test data"""
    global next_tab_id, next_tag_id

    # Test tabs
    test_tabs = [
        ("https://www.github.com", "GitHub - Where the world builds software"),
        ("https://www.stackoverflow.com", "Stack Overflow - Q&A for developers"),
        ("https://www.python.org", "Welcome to Python.org"),
        ("https://www.apple.com", "Apple - Innovate. Create. Build."),
        ("https://news.ycombinator.com", "Hacker News"),
    ]

    for url, title in test_tabs:
        tab_id = get_next_tab_id()
        tabs_db[tab_id] = {
            "url": url,
            "title": title,
            "notes": None,
            "saved_at": datetime.now().isoformat() + "Z",
            "is_archived": 0,
        }

    # Test tags
    tag_names = ["Development", "News", "Reference"]
    for tag_name in tag_names:
        tag_id = get_next_tag_id()
        tags_db[tag_id] = {"name": tag_name}

    # Associate tags with tabs
    tab_tags_db[1] = [1, 2]  # GitHub - Development, News
    tab_tags_db[2] = [1, 3]  # Stack Overflow - Development, Reference
    tab_tags_db[5] = [2]  # Hacker News - News


# ============================================================
# TAB ENDPOINTS
# ============================================================


@app.route("/api/tabs", methods=["POST"])
def save_tab():
    """Save a new tab"""
    try:
        data = request.json
        url = data.get("url")
        title = data.get("title")

        if not url or not title:
            return jsonify({"error": "URL and title required"}), 400

        tab_id = get_next_tab_id()
        tabs_db[tab_id] = {
            "url": url,
            "title": title,
            "notes": None,
            "saved_at": datetime.now().isoformat() + "Z",
            "is_archived": 0,
        }

        return (
            jsonify({"id": tab_id, "status": "saved", "url": url, "title": title}),
            201,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tabs", methods=["GET"])
def get_tabs():
    """Get all saved tabs"""
    try:
        archived = request.args.get("archived", "false").lower() == "true"

        result = []
        for tab_id, tab_data in tabs_db.items():
            if tab_data.get("is_archived", 0) == (1 if archived else 0):
                result.append(tab_to_dict_with_tags(tab_id, tab_data))

        # Sort by saved_at descending (newest first)
        result.sort(key=lambda x: x["saved_at"], reverse=True)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tabs/<int:tab_id>", methods=["GET"])
def get_tab(tab_id):
    """Get a single tab"""
    try:
        if tab_id not in tabs_db:
            return jsonify({"error": "Tab not found"}), 404

        tab = tab_to_dict_with_tags(tab_id, tabs_db[tab_id])
        return jsonify(tab), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tabs/<int:tab_id>", methods=["DELETE"])
def delete_tab(tab_id):
    """Delete a tab"""
    try:
        if tab_id not in tabs_db:
            return jsonify({"error": "Tab not found"}), 404

        del tabs_db[tab_id]
        if tab_id in tab_tags_db:
            del tab_tags_db[tab_id]

        return jsonify({"status": "deleted", "id": tab_id}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tabs/<int:tab_id>/archive", methods=["PUT"])
def archive_tab(tab_id):
    """Archive or unarchive a tab"""
    try:
        if tab_id not in tabs_db:
            return jsonify({"error": "Tab not found"}), 404

        data = request.json
        is_archived = data.get("archived", True)

        tabs_db[tab_id]["is_archived"] = 1 if is_archived else 0

        return jsonify({"status": "updated", "archived": is_archived}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# TAG ENDPOINTS
# ============================================================


@app.route("/api/tags", methods=["GET"])
def get_tags():
    """Get all tags"""
    try:
        result = [
            {"id": tag_id, "name": tag_data["name"]}
            for tag_id, tag_data in tags_db.items()
        ]
        result.sort(key=lambda x: x["name"])

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tabs/<int:tab_id>/tags", methods=["POST"])
def add_tag(tab_id):
    """Add a tag to a tab"""
    try:
        if tab_id not in tabs_db:
            return jsonify({"error": "Tab not found"}), 404

        data = request.json
        tag_name = data.get("tag", "").strip()

        if not tag_name:
            return jsonify({"error": "Tag name required"}), 400

        # Find or create tag
        tag_id = None
        for tid, tdata in tags_db.items():
            if tdata["name"] == tag_name:
                tag_id = tid
                break

        if tag_id is None:
            tag_id = get_next_tag_id()
            tags_db[tag_id] = {"name": tag_name}

        # Associate tag with tab
        if tab_id not in tab_tags_db:
            tab_tags_db[tab_id] = []

        if tag_id not in tab_tags_db[tab_id]:
            tab_tags_db[tab_id].append(tag_id)

        return jsonify({"status": "tagged", "tag": tag_name}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tabs/<int:tab_id>/tags/<tag_name>", methods=["DELETE"])
def remove_tag(tab_id, tag_name):
    """Remove a tag from a tab"""
    try:
        if tab_id not in tabs_db:
            return jsonify({"error": "Tab not found"}), 404

        # Find tag by name
        tag_id = None
        for tid, tdata in tags_db.items():
            if tdata["name"] == tag_name:
                tag_id = tid
                break

        if tag_id and tab_id in tab_tags_db:
            if tag_id in tab_tags_db[tab_id]:
                tab_tags_db[tab_id].remove(tag_id)

        return jsonify({"status": "untagged"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# SEARCH ENDPOINT
# ============================================================


@app.route("/api/search", methods=["GET"])
def search_tabs():
    """
    Search tabs by URL, title, notes, or tag.

    Query parameters:
    - q: search query (required)
    - type: 'all' (default), 'name', 'tag'

    Examples:
    - /api/search?q=github              # Search by name/url/notes
    - /api/search?q=Development&type=tag  # Search by tag name
    - /api/search?q=Development         # Search by all (will match tag or name)
    """
    try:
        q = request.args.get("q", "").strip().lower()
        search_type = request.args.get("type", "all").lower()

        if not q or len(q) < 2:
            return jsonify({"error": "Query too short (minimum 2 chars)"}), 400

        results = []

        # Search by tag specifically
        if search_type == "tag":
            results = get_tabs_by_tag(q)

        # Search by name/url/notes specifically
        elif search_type == "name":
            for tab_id, tab_data in tabs_db.items():
                if (
                    q in tab_data["url"].lower()
                    or q in tab_data["title"].lower()
                    or (tab_data.get("notes") and q in tab_data["notes"].lower())
                ):
                    results.append(tab_to_dict_with_tags(tab_id, tab_data))

        # Search all (default): both tags and name/url/notes
        else:
            # First, get tabs matching the tag
            tag_results = get_tabs_by_tag(q)
            tab_ids_from_tags = {tab["id"] for tab in tag_results}
            results.extend(tag_results)

            # Then, get tabs matching name/url/notes (avoid duplicates)
            for tab_id, tab_data in tabs_db.items():
                if tab_id not in tab_ids_from_tags:
                    if (
                        q in tab_data["url"].lower()
                        or q in tab_data["title"].lower()
                        or (tab_data.get("notes") and q in tab_data["notes"].lower())
                    ):
                        results.append(tab_to_dict_with_tags(tab_id, tab_data))

        # Sort by saved_at descending
        results.sort(key=lambda x: x["saved_at"], reverse=True)

        return jsonify(results[:50]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# STATS ENDPOINT
# ============================================================


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Get statistics"""
    try:
        active_count = sum(1 for t in tabs_db.values() if t.get("is_archived", 0) == 0)
        archived_count = sum(
            1 for t in tabs_db.values() if t.get("is_archived", 0) == 1
        )
        tag_count = len(tags_db)

        return (
            jsonify(
                {
                    "active_tabs": active_count,
                    "archived_tabs": archived_count,
                    "total_tags": tag_count,
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# HEALTH CHECK
# ============================================================


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    try:
        return (
            jsonify(
                {
                    "status": "ok",
                    "timestamp": datetime.now().isoformat() + "Z",
                    "tabs_stored": len(tabs_db),
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


# ============================================================
# API DOCUMENTATION
# ============================================================


@app.route("/", methods=["GET"])
def index():
    """API documentation"""
    return (
        jsonify(
            {
                "name": "Tab Manager API (Mock)",
                "version": "1.0",
                "description": "Mock API for iOS app testing",
                "endpoints": {
                    "POST /api/tabs": "Save a new tab",
                    "GET /api/tabs": "Get all tabs (with tags) (?archived=true for archived)",
                    "GET /api/tabs/<id>": "Get single tab with tags",
                    "DELETE /api/tabs/<id>": "Delete a tab",
                    "PUT /api/tabs/<id>/archive": "Archive/unarchive tab",
                    "GET /api/tags": "List all tags",
                    "POST /api/tabs/<id>/tags": "Add tag to tab",
                    "DELETE /api/tabs/<id>/tags/<tag_name>": "Remove tag from tab",
                    "GET /api/search": "Search tabs by name/tag (?q=query&type=all|name|tag)",
                    "GET /api/stats": "Get statistics",
                    "GET /api/health": "Health check",
                },
                "search_examples": {
                    "/api/search?q=github": "Search name/url/tags for 'github'",
                    "/api/search?q=Development&type=tag": "Search tabs with 'Development' tag",
                    "/api/search?q=python&type=name": "Search name/url/notes for 'python'",
                },
                "note": "Data is in-memory only (resets on restart)",
            }
        ),
        200,
    )


# ============================================================
# MAIN - RUN THE API
# ============================================================

if __name__ == "__main__":
    # Seed with test data
    seed_data()

    # Print banner
    print("=" * 60)
    print("Tab Manager Mock API")
    print("=" * 60)
    print("✓ Starting on http://localhost:5050")
    print("✓ Seeded with 5 test tabs and 3 tags")
    print("✓ API docs: http://localhost:5050/")
    print()
    print("To expose publicly with ngrok:")
    print("  ngrok http 5050")
    print()
    print("Then update iOS app Settings with the ngrok URL")
    print("=" * 60)
    print()

    # Run the server
    app.run(host="0.0.0.0", port=5050, debug=True)
