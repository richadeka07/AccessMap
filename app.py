"""
from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
"""

"""
from flask import Flask, render_template, request

app = Flask(__name__)

# Temporary demonstration data.
# We will connect this to SQLite later.

places = [
    {
        "id": 1,
        "name": "Sample General Hospital",
        "category": "Hospital",
        "area": "Guwahati",
        "description": "A demonstration healthcare facility listing.",
        "facilities": ["Ramps", "Accessible parking"],
        "image": None
    },
    {
        "id": 2,
        "name": "Sample Medical Centre",
        "category": "Hospital",
        "area": "Guwahati",
        "description": "A demonstration medical centre listing.",
        "facilities": ["Lifts", "Accessible toilets"],
        "image": None
    },
    {
        "id": 3,
        "name": "Sample College",
        "category": "College",
        "area": "Guwahati",
        "description": "A demonstration educational institution listing.",
        "facilities": ["Ramps", "Wheelchair pathways"],
        "image": None
    },
    {
        "id": 4,
        "name": "Sample Government Office",
        "category": "Government Building",
        "area": "Guwahati",
        "description": "A demonstration public building listing.",
        "facilities": ["Step-free entrance"],
        "image": None
    },
    {
        "id": 5,
        "name": "Sample Transport Station",
        "category": "Transport",
        "area": "Guwahati",
        "description": "A demonstration transport facility listing.",
        "facilities": ["Ramps", "Accessible seating"],
        "image": None
    }
]

categories = [
    "Hospital",
    "College",
    "Government Building",
    "Transport"
]

facility_options = [
    "Ramps",
    "Accessible parking",
    "Wheelchair pathways",
    "Lifts",
    "Accessible toilets",
    "Accessible seating"
]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/explore")
def explore():

    search_query = request.args.get("q", "").strip()
    selected_category = request.args.get("category", "")
    selected_facility = request.args.get("facility", "")

    filtered_places = places

    # Search by place name or area
    if search_query:
        filtered_places = [
            place for place in filtered_places
            if search_query.lower() in place["name"].lower()
            or search_query.lower() in place["area"].lower()
        ]

    # Filter by category
    if selected_category:
        filtered_places = [
            place for place in filtered_places
            if place["category"] == selected_category
        ]

    # Filter by facility
    if selected_facility:
        filtered_places = [
            place for place in filtered_places
            if selected_facility in place["facilities"]
        ]

    return render_template(
        "explore.html",
        places=filtered_places,
        categories=categories,
        facility_options=facility_options,
        search_query=search_query,
        selected_category=selected_category,
        selected_facility=selected_facility
    )


if __name__ == "__main__":
    app.run(debug=True)
"""



from flask import Flask, render_template, request, abort, redirect, url_for, jsonify
import urllib.request
import urllib.error
import json
import sqlite3
from datetime import datetime

app = Flask(__name__)


# =====================================
# DEMONSTRATION PLACE DATA
# =====================================

places = [
    {
        "id": 1,
        "name": "Sample General Hospital",
        "category": "Hospital",
        "area": "Guwahati, Assam",
        "description": "A demonstration healthcare facility listing.",
        "image": None,
        "last_updated": "28 December 2026",
        "information_status": "Community-reported",
        "facilities": [
            {"name": "Accessible parking", "status": "Available"},
            {"name": "Step-free entrance and ramps", "status": "Available"},
            {"name": "Wheelchair-friendly pathways", "status": "Unknown"},
            {"name": "Lifts and elevators", "status": "Available"},
            {"name": "Accessible toilets", "status": "Not available"},
            {"name": "Accessible seating", "status": "Unknown"},
            {"name": "Directional signs", "status": "Available"},
            {"name": "Drop-off points", "status": "Available"},
            {"name": "Obstacles and barriers", "status": "Unknown"},
            {"name": "Braille and tactile information", "status": "Not applicable"}
        ]
    },

    {
        "id": 2,
        "name": "Sample Medical Centre",
        "category": "Hospital",
        "area": "Guwahati, Assam",
        "description": "A demonstration medical centre listing.",
        "image": None,
        "last_updated": "28 December 2026",
        "information_status": "Unverified",
        "facilities": [
            {"name": "Accessible parking", "status": "Unknown"},
            {"name": "Step-free entrance and ramps", "status": "Available"},
            {"name": "Wheelchair-friendly pathways", "status": "Available"},
            {"name": "Lifts and elevators", "status": "Unknown"},
            {"name": "Accessible toilets", "status": "Available"},
            {"name": "Accessible seating", "status": "Unknown"},
            {"name": "Directional signs", "status": "Unknown"},
            {"name": "Drop-off points", "status": "Available"},
            {"name": "Obstacles and barriers", "status": "Unknown"},
            {"name": "Braille and tactile information", "status": "Unknown"}
        ]
    },

    {
        "id": 3,
        "name": "Sample College",
        "category": "College",
        "area": "Guwahati, Assam",
        "description": "A demonstration educational institution listing.",
        "image": None,
        "last_updated": "28 December 2026",
        "information_status": "Community-reported",
        "facilities": [
            {"name": "Accessible parking", "status": "Unknown"},
            {"name": "Step-free entrance and ramps", "status": "Available"},
            {"name": "Wheelchair-friendly pathways", "status": "Available"},
            {"name": "Lifts and elevators", "status": "Not available"},
            {"name": "Accessible toilets", "status": "Unknown"},
            {"name": "Accessible seating", "status": "Available"},
            {"name": "Directional signs", "status": "Available"},
            {"name": "Drop-off points", "status": "Unknown"},
            {"name": "Obstacles and barriers", "status": "Unknown"},
            {"name": "Braille and tactile information", "status": "Unknown"}
        ]
    },

    {
        "id": 4,
        "name": "Sample Government Office",
        "category": "Government Building",
        "area": "Guwahati, Assam",
        "description": "A demonstration public building listing.",
        "image": None,
        "last_updated": "28 December 2026",
        "information_status": "Unverified",
        "facilities": [
            {"name": "Accessible parking", "status": "Available"},
            {"name": "Step-free entrance and ramps", "status": "Unknown"},
            {"name": "Wheelchair-friendly pathways", "status": "Unknown"},
            {"name": "Lifts and elevators", "status": "Available"},
            {"name": "Accessible toilets", "status": "Unknown"},
            {"name": "Accessible seating", "status": "Available"},
            {"name": "Directional signs", "status": "Unknown"},
            {"name": "Drop-off points", "status": "Unknown"},
            {"name": "Obstacles and barriers", "status": "Unknown"},
            {"name": "Braille and tactile information", "status": "Unknown"}
        ]
    },

    {
        "id": 5,
        "name": "Sample Transport Station",
        "category": "Transport",
        "area": "Guwahati, Assam",
        "description": "A demonstration transport facility listing.",
        "image": None,
        "last_updated": "28 December 2026",
        "information_status": "Community-reported",
        "facilities": [
            {"name": "Accessible parking", "status": "Unknown"},
            {"name": "Step-free entrance and ramps", "status": "Available"},
            {"name": "Wheelchair-friendly pathways", "status": "Available"},
            {"name": "Lifts and elevators", "status": "Unknown"},
            {"name": "Accessible toilets", "status": "Available"},
            {"name": "Accessible seating", "status": "Available"},
            {"name": "Directional signs", "status": "Available"},
            {"name": "Drop-off points", "status": "Available"},
            {"name": "Obstacles and barriers", "status": "Unknown"},
            {"name": "Braille and tactile information", "status": "Unknown"}
        ]
    }
]


categories = [
    "Hospital",
    "College",
    "Government Building",
    "Transport"
]

facility_options = [
    "Accessible parking",
    "Step-free entrance and ramps",
    "Wheelchair-friendly pathways",
    "Lifts and elevators",
    "Accessible toilets",
    "Accessible seating"
]

# Temporary storage for community reports
# =====================================
# SQLITE DATABASE
# =====================================

DATABASE = "accessmap.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            place_id INTEGER NOT NULL,
            place_name TEXT NOT NULL,
            facility TEXT NOT NULL,
            status TEXT NOT NULL,
            description TEXT NOT NULL,
            verification_status TEXT NOT NULL,
            submitted_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


initialize_database()

# =====================================
# HOMEPAGE
# =====================================

@app.route("/")
def home():
    return render_template("index.html")


# =====================================
# EXPLORE PLACES
# =====================================

@app.route("/explore")
def explore():

    search_query = request.args.get("q", "").strip()
    selected_category = request.args.get("category", "")
    selected_facility = request.args.get("facility", "")

    filtered_places = places

    if search_query:
        filtered_places = [
            place for place in filtered_places
            if search_query.lower() in place["name"].lower()
            or search_query.lower() in place["area"].lower()
        ]

    if selected_category:
        filtered_places = [
            place for place in filtered_places
            if place["category"] == selected_category
        ]

    if selected_facility:
        filtered_places = [
            place for place in filtered_places
            if any(
                facility["name"] == selected_facility
                and facility["status"] == "Available"
                for facility in place["facilities"]
            )
        ]

    return render_template(
        "explore.html",
        places=filtered_places,
        categories=categories,
        facility_options=facility_options,
        search_query=search_query,
        selected_category=selected_category,
        selected_facility=selected_facility
    )


# =====================================
# INDIVIDUAL PLACE DETAILS
# =====================================

@app.route("/place/<int:place_id>")
def place_details(place_id):

    selected_place = next(
        (place for place in places if place["id"] == place_id),
        None
    )

    if selected_place is None:
        abort(404)

    return render_template(
        "place_details.html",
        place=selected_place
    )

@app.route("/report/<int:place_id>", methods=["GET", "POST"])
def report_issue(place_id):
    place = next((p for p in places if p["id"] == place_id), None)

    if place is None:
        abort(404)

    if request.method == "POST":
        facility_name = request.form.get("facility")
        status = request.form.get("status")
        description = request.form.get("description", "").strip()

        valid_facilities = [f["name"] for f in place["facilities"]]
        valid_statuses = [
            "Available",
            "Not available",
            "Unknown",
            "Not applicable"
        ]

        if (
            facility_name not in valid_facilities
            or status not in valid_statuses
            or not description
        ):
            return render_template(
                "report.html",
                place=place,
                error="Please complete all fields correctly."
            )

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO reports (
                place_id,
                place_name,
                facility,
                status,
                description,
                verification_status,
                submitted_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            place_id,
            place["name"],
            facility_name,
            status,
            description,
            "Community-reported · Pending review",
            datetime.now().strftime("%d %B %Y, %I:%M %p")
        ))

        conn.commit()
        conn.close()

        return render_template(
            "report_success.html",
            place=place
        )

    return render_template("report.html", place=place)


@app.route("/ai-assist", methods=["POST"])
def ai_assist():
    data = request.get_json()

    observation = data.get("observation", "").strip()
    place_id = data.get("place_id")

    if not observation:
        return jsonify({"error": "Please describe your observation."}), 400

    place = next(
        (p for p in places if str(p["id"]) == str(place_id)),
        None
    )

    if place is None:
        return jsonify({"error": "Place not found."}), 404

    facilities = [f["name"] for f in place["facilities"]]

    prompt = f"""
You are an accessibility report assistant for AccessMap.

Analyse the visitor's observation.

Available facilities:
{json.dumps(facilities)}

Allowed statuses:
Available, Not available, Unknown, Not applicable

Visitor observation:
{observation}

Return ONLY valid JSON in this exact format:
{{
  "facility": "exact facility name from the list",
  "status": "one allowed status",
  "reason": "short explanation"
}}

Rules:
- Select only a facility from the provided list.
- Never invent facts.
- If the observation is unclear, use Unknown.
- Suggest a status based only on the observation.
- Do not claim the information is verified.
"""

    payload = {
        "model": "qwen2.5:3b",
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    try:
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))

        ai_result = json.loads(result["response"])

        if ai_result.get("facility") not in facilities:
            return jsonify({"error": "AI could not identify a valid facility. Please select manually."}), 422

        allowed_statuses = [
            "Available",
            "Not available",
            "Unknown",
            "Not applicable"
        ]

        if ai_result.get("status") not in allowed_statuses:
            ai_result["status"] = "Unknown"

        return jsonify({
            "facility": ai_result["facility"],
            "status": ai_result["status"],
            "reason": ai_result.get("reason", ""),
            "notice": "AI suggestion only. Human review is required."
        })

    except urllib.error.URLError:
        return jsonify({
            "error": "Cannot connect to Ollama. Make sure Ollama is running."
        }), 503

    except Exception as e:
        return jsonify({
            "error": "AI analysis failed. Please complete the form manually."
        }), 500


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":
    app.run(debug=True)
