from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_cors import CORS
from app.errors import (
    AppError,
    ZohoAuthError,
    ZohoApiError,
    OpenAIAuthError,
    OpenAIAPIError
)


app = Flask(__name__, template_folder="../templates", static_folder="../static")
CORS(app)

@app.get("/")
def index():
    return redirect(url_for("ui_form"))

@app.route("/ask", methods=["POST"])
def assistant():
    data = request.get_json()
    prompt = (data or {}).get("prompt")

    if not prompt:
        return jsonify({"mode": "error", "source": "app", "message": "Aucun prompt fourni."}), 400

    try:
        from app.orchestrator import process_user_prompt
        result = process_user_prompt(prompt)
        return jsonify({"response": result})
    except (ZohoAuthError, ZohoApiError, OpenAIAuthError, OpenAIAPIError, AppError) as e:
        status = 401 if isinstance(e, (ZohoAuthError, OpenAIAuthError)) else 502
        return jsonify({"mode": "error", "source": getattr(e, "source", "app"), "message": str(e)}), status
    except Exception as e:
        return jsonify({"mode": "error", "source": "app", "message": f"Erreur lors du traitement : {str(e)}"}), 500


@app.get("/ui")
def ui_form():
    return render_template("ui.html", result=None, error=None)


@app.post("/ui")
def ui_submit():
    prompt = (request.form or {}).get("prompt", "").strip()
    if not prompt:
        return render_template(
            "ui.html",
            result=None,
            error={"source": "app", "message": "Aucun prompt fourni."}
        ), 400

    try:
        from app.orchestrator import process_user_prompt
        result = process_user_prompt(prompt)
        return render_template("ui.html", result={"text": result}, error=None)
    except (ZohoAuthError, ZohoApiError, OpenAIAuthError, OpenAIAPIError, AppError) as e:
        status = 401 if isinstance(e, (ZohoAuthError, OpenAIAuthError)) else 502
        return render_template(
            "ui.html",
            result=None,
            error={"source": getattr(e, "source", "app"), "message": str(e)}
        ), status
    except Exception as e:
        return render_template(
            "ui.html",
            result=None,
            error={"source": "app", "message": f"Erreur lors du traitement : {str(e)}"}
        ), 500


# @app.route("/ask", methods=["POST"])
# def assistant():
#     data = request.get_json()
#     prompt = data.get("prompt")

#     if not prompt:
#         return jsonify({"mode": "error", "text": "Aucun prompt fourni."})

#     print("📨 Prompt reçu :", prompt)

#     try:
#         result = orchestrate(prompt)
#         return jsonify(result)

#     except Exception as e:
#         return jsonify({"mode": "error", "text": f"Erreur lors du traitement : {str(e)}"})

    
