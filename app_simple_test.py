"""
BOOL AI Server - Simple Test Version
간단한 테스트용 버전 (인증 없이 /detect 엔드포인트만)
"""
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health():
    """헬스 체크"""
    return jsonify({
        "status": "running",
        "service": "BOOL AI Server (Test Mode - No Auth)",
        "version": "1.0.0-test"
    }), 200


@app.route('/detect', methods=['POST'])
def detect():
    """
    화재 감지 테스트 API (인증 없음)
    실제 AI 모델 대신 mock 데이터 반환
    """
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']
        print(f"✅ Received image: {file.filename}")

        # Mock 응답 (화재 감지된 것으로 가정)
        response = {
            "status": "wildfire",
            "has_fire": True,
            "has_smoke": True,
            "confidence": 85.5,
            "boxes": [
                {
                    "x1": 100,
                    "y1": 100,
                    "x2": 300,
                    "y2": 300,
                    "confidence": 0.92,
                    "class": "fire"
                },
                {
                    "x1": 150,
                    "y1": 50,
                    "x2": 250,
                    "y2": 150,
                    "confidence": 0.78,
                    "class": "smoke"
                }
            ],
            "scene_analysis": {
                "scene_type": "wildfire",
                "wildfire_prob": 0.85,
                "urban_prob": 0.15,
                "confidence": 0.85
            },
            "annotated_image": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        }

        print(f"✅ Mock detection completed: has_fire={response['has_fire']}, confidence={response['confidence']}")
        return jsonify(response), 200

    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("🔥 BOOL AI Server - SIMPLE TEST MODE")
    print("=" * 60)
    print("No authentication required")
    print("Endpoint: POST /detect")
    print("Returns mock fire detection data")
    print("=" * 60)

    app.run(host='0.0.0.0', port=5001, debug=True)
