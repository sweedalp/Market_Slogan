# ============================================================
#  app.py  –  Flask Web Server for Marketing Slogan Generator
# ============================================================

import os
from flask import Flask, render_template, request, jsonify
from openai import AzureOpenAI
from dotenv import load_dotenv
from prompt_library import PROMPT_LIBRARY

load_dotenv()

app = Flask(__name__)

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-12-01-preview",
)

DEPLOYMENT_NAME = os.getenv("AZURE_DEPLOYMENT_NAME", "gpt-4.1")


@app.route("/")
def index():
    """Serve the main page."""
    templates_info = {
        key: {"name": t.name, "description": t.description}
        for key, t in PROMPT_LIBRARY.items()
    }
    return render_template("index.html", templates=templates_info)


@app.route("/generate", methods=["POST"])
def generate():
    """API endpoint: receive form data, call Azure OpenAI, return slogans."""
    data = request.get_json()

    product      = data.get("product", "").strip()
    audience     = data.get("audience", "").strip()
    tone         = data.get("tone", "").strip()
    template_key = data.get("template", "professional")

    if not product or not audience or not tone:
        return jsonify({"error": "Please fill in all fields."}), 400

    if template_key not in PROMPT_LIBRARY:
        return jsonify({"error": f"Unknown template: {template_key}"}), 400

    template = PROMPT_LIBRARY[template_key]
    user_message = template.build_user_message(
        product=product, audience=audience, tone=tone
    )

    try:
        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": template.system_prompt},
                {"role": "user",   "content": user_message},
            ],
            temperature=0.8,
            max_tokens=300,
        )
        result = response.choices[0].message.content.strip()
        return jsonify({
            "slogans": result,
            "template_name": template.name,
            "system_prompt": template.system_prompt,
            "user_prompt": user_message,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
