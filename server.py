import json
from flask import Flask, request, Response, jsonify
from langchain_openai import ChatOpenAI
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

chat_model = ChatOpenAI(
    model="Qwen2.5-7B-Instruct-lora",
    api_key="EMPTY",
    openai_api_base="http://localhost:22222/v1",
    temperature=0.1
)

app = Flask(__name__)

@app.route('/chat', methods=['POST'])
def chat_api():
    data = request.json
    request_id = data.get('request_id')
    phone_number = data.get('phone_number')
    query = data.get('query')

    logger.info("Processing request: %s", request_id)
    logger.info("Processing user: %s", phone_number)
    logger.info("Processing query: %s", query)

    if not request_id or not phone_number or not query:
        return jsonify({"error": "Missing required fields"}), 400

    def generate_response():
        for chunk in chat_model.stream(query):
            json_chunk = json.dumps({
                "request_id": request_id,
                "phone_number": phone_number,
                "response": chunk.content
            }, ensure_ascii=False)
            yield json_chunk + '\n'

    return Response(generate_response(), content_type='application/json; charset=utf-8')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=42400, threaded=True)
