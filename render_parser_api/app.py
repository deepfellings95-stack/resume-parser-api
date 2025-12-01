from flask import Flask, request, jsonify
from openai import OpenAI
import os

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return {"message": "Resume Parser API running on Render"}

@app.route("/parse", methods=["POST"])
def parse_resume():
    try:
        data = request.json
        resume_text = data.get("text", "")

        if not resume_text:
            return jsonify({"error": "Missing resume text"}), 400

        key = os.getenv("OPENRouter_CHATGPT_KEY")
        if not key:
            return jsonify({"error": "Missing OpenRouter API key"}), 500

        prompt = f"""
Extract structured resume information in JSON format.

Fields:
- name
- email
- phone
- skills (list)
- education (list)
- experience (list)

Resume:
\"\"\"{resume_text}\"\"\"

IMPORTANT:
- Return ONLY valid JSON.
- No ```json``` wrapper.
"""

        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=key,
            default_headers={
                "HTTP-Referer": "https://your-render-app.onrender.com",
                "X-Title": "Resume Parser API"
            }
        )

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b:free",
            messages=[{"role": "user", "content": prompt}],
        )

        output = response.choices[0].message.content
        return jsonify({"result": output})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
