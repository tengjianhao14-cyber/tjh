from flask import Flask, request, jsonify, send_from_directory, abort
from rag.retrieval import process_query
from rag.config import IMAGE_DIR, ALLOWED_EXTENSIONS
import os
import logging

logger = logging.getLogger("RAG-Service")

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False


# 路由定义
@app.route('/RagService/search', methods=['GET'])
def searchRag():
    query = request.args.get('q', '')
    top_k = request.args.get('top_k', '5')
    if not query:
        return jsonify({"error": "缺少查询参数 'q'"}), 400
    try:
        top_k = int(top_k)
        if top_k <= 0 or top_k > 50:
            return jsonify({"error": "top_k 必须为1-50之间的整数"}), 400
    except ValueError:
        return jsonify({"error": "无效的 top_k 参数"}), 400

    response, status_code = process_query(query, top_k)
    return jsonify(response), status_code


@app.route('/RagService/health', methods=['GET'])
def health_check():
    from rag.core import get_system_status
    status, message, details = get_system_status()
    if status == "ready":
        return jsonify({
            "status": status,
            "message": message,
            **details
        }), 200
    return jsonify({
        "status": status,
        "message": message
    }), 503


@app.route('/RagService/image', methods=['GET'])
def searchimg():
    filename = request.args.get('img', '')
    if not filename:
        abort(400, "缺少文件名参数 (使用 ?img=filename.jpg)")
    if any(char in filename for char in ['/', '\\', '..']):
        abort(400, "无效文件名")
    if '.' not in filename or filename.rsplit('.', 1)[1].lower() not in ALLOWED_EXTENSIONS:
        abort(400, "不支持的文件格式")

    file_path = os.path.join(IMAGE_DIR, filename)
    if not os.path.isfile(file_path):
        abort(404, "文件不存在")

    return send_from_directory(IMAGE_DIR, filename)

