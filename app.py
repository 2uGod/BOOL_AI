"""
BOOL AI Server - 화재 감지 전용 서버
YOLOv8 + CLIP 기반 화재/연기 감지 및 장면 분류
"""
import os
import base64
from io import BytesIO

from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
from PIL import Image
import torch
from ultralytics import YOLO
from transformers import CLIPProcessor, CLIPModel

# ========================
# Flask App 초기화
# ========================
app = Flask(__name__)
CORS(app)

# ========================
# AI 모델 설정
# ========================
YOLO_MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "best_2.pt")
CLIP_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

yolo_model = None
clip_model = None
clip_processor = None

# ========================
# 설정
# ========================
CONF_FIRE = 0.50
CONF_SMOKE = 0.45
ROI_SCALE = 1.6
ROI_DOWN_EXTRA = 0.6
MIN_BOX_AREA_RATIO = 0.005

CLIP_TEXTS = [
    "wildfire burning in forest with trees and vegetation",
    "fire in urban area with buildings roads and vehicles"
]

# ========================
# 모델 로딩 함수
# ========================
def load_models():
    """AI 모델을 lazy loading (Segmentation fault 방지)"""
    global yolo_model, clip_model, clip_processor

    if yolo_model is None:
        try:
            print("🔥 Loading YOLO model...")
            # 메모리 안정성을 위해 CPU에서 먼저 로드
            import os
            os.environ['OMP_NUM_THREADS'] = '1'  # 멀티스레딩 충돌 방지
            os.environ['MKL_NUM_THREADS'] = '1'
            
            yolo_model = YOLO(YOLO_MODEL_PATH)
            print("✅ YOLO model loaded")
        except Exception as e:
            print(f"❌ YOLO loading failed: {e}")
            import traceback
            traceback.print_exc()
            raise
        except SystemError as e:
            print(f"❌ YOLO loading system error (possible segmentation fault): {e}")
            raise RuntimeError("YOLO 모델 로딩 중 시스템 오류 발생. Python 버전 호환성을 확인하세요.")
        except BaseException as e:
            print(f"❌ YOLO loading fatal error: {e}")
            raise RuntimeError(f"YOLO 모델 로딩 중 치명적 오류: {e}")

    if clip_model is None:
        try:
            print("🎨 Loading CLIP model...")
            # CLIP 모델 로딩 시 메모리 제한
            clip_model = CLIPModel.from_pretrained(
                "openai/clip-vit-base-patch32",
                torch_dtype=torch.float32  # float32로 명시적 지정
            ).to(CLIP_DEVICE)
            clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
            print(f"✅ CLIP model loaded on {CLIP_DEVICE}")
        except Exception as e:
            print(f"❌ CLIP loading failed: {e}")
            import traceback
            traceback.print_exc()
            raise
        except SystemError as e:
            print(f"❌ CLIP loading system error (possible segmentation fault): {e}")
            raise RuntimeError("CLIP 모델 로딩 중 시스템 오류 발생. Python 버전 호환성을 확인하세요.")
        except BaseException as e:
            print(f"❌ CLIP loading fatal error: {e}")
            raise RuntimeError(f"CLIP 모델 로딩 중 치명적 오류: {e}")

# ========================
# 유틸리티 함수
# ========================
def crop_context_roi(frame, boxes_xyxy, scale=ROI_SCALE, down_extra=ROI_DOWN_EXTRA):
    """화재 주변 ROI 추출"""
    if not boxes_xyxy:
        return frame, (0, 0, frame.shape[1], frame.shape[0])

    h, w = frame.shape[:2]
    x1 = min(b[0] for b in boxes_xyxy)
    y1 = min(b[1] for b in boxes_xyxy)
    x2 = max(b[2] for b in boxes_xyxy)
    y2 = max(b[3] for b in boxes_xyxy)

    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    bw, bh = (x2 - x1) * scale, (y2 - y1) * scale

    ny1 = int(cy - bh * (0.5 - down_extra))
    ny2 = int(cy + bh * (0.5 + down_extra))
    nx1 = int(cx - bw / 2)
    nx2 = int(cx + bw / 2)

    nx1, ny1 = max(0, nx1), max(0, ny1)
    nx2, ny2 = min(w, nx2), min(h, ny2)

    if nx2 - nx1 < 10 or ny2 - ny1 < 10:
        return frame, (0, 0, w, h)

    return frame[ny1:ny2, nx1:nx2], (nx1, ny1, nx2, ny2)


def classify_scene_with_clip(roi_bgr):
    """CLIP으로 장면 분류"""
    roi_rgb = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(roi_rgb)

    inputs = clip_processor(text=CLIP_TEXTS, images=pil_image, return_tensors="pt", padding=True)
    inputs = {k: v.to(CLIP_DEVICE) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = clip_model(**inputs)
        probs = outputs.logits_per_image.softmax(dim=1)[0].cpu().numpy()

    wildfire_prob = float(probs[0])
    urban_prob = float(probs[1])

    scene_type = "wildfire" if wildfire_prob > urban_prob else "urban_fire"

    return {
        "scene_type": scene_type,
        "wildfire_prob": wildfire_prob,
        "urban_prob": urban_prob,
        "confidence": float(max(probs))
    }


def draw_annotations(frame, boxes, scene_info, final_label):
    """결과 그리기"""
    annotated = frame.copy()

    for box in boxes:
        x1, y1, x2, y2, conf, cls_name = box
        color = (0, 255, 255) if cls_name == "fire" else (255, 255, 0)
        cv2.rectangle(annotated, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
        label = f"{cls_name} {conf:.2f}"
        cv2.putText(annotated, label, (int(x1), int(y1) - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    info_text = f"{final_label.upper()}"
    if scene_info:
        info_text += f" (conf: {scene_info['confidence']:.2f})"
    cv2.putText(annotated, info_text, (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)

    return annotated


# ========================
# API 엔드포인트
# ========================
@app.route('/health', methods=['GET'])
def health():
    """헬스 체크"""
    return jsonify({
        "status": "running",
        "service": "BOOL AI Server",
        "version": "1.0.0",
        "models": {
            "yolo": "best_2.pt",
            "clip": "openai/clip-vit-base-patch32"
        },
        "device": CLIP_DEVICE
    }), 200


@app.route('/detect', methods=['POST'])
def detect():
    """
    화재 감지 전용 API

    Request:
        - file: 이미지 파일 (multipart/form-data)

    Response:
        - status: wildfire | urban_fire | no_fire
        - has_fire: boolean
        - has_smoke: boolean
        - confidence: float (0-100)
        - boxes: [{x1, y1, x2, y2, confidence, class}]
        - scene_analysis: {scene_type, wildfire_prob, urban_prob}
        - annotated_image: base64 string
    """
    try:
        # 이미지 받기
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']
        image_bytes = file.read()

        # 이미지 디코딩
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({"error": "Invalid image format"}), 400

        H, W = frame.shape[:2]

        # YOLO 화재 감지
        results = yolo_model(frame, conf=0.25, iou=0.5, verbose=False)[0]

        has_fire = False
        has_smoke = False
        boxes_data = []
        roi_boxes = []

        if results.boxes is not None and len(results.boxes) > 0:
            for b in results.boxes:
                cls_name = results.names.get(int(b.cls[0].item()), "").lower()
                conf = float(b.conf[0].item())
                x1, y1, x2, y2 = [int(v) for v in b.xyxy[0].tolist()]

                if cls_name == "fire" and conf >= CONF_FIRE:
                    has_fire = True
                if cls_name == "smoke" and conf >= CONF_SMOKE:
                    has_smoke = True

                if (cls_name == "fire" and conf >= CONF_FIRE) or \
                   (cls_name == "smoke" and conf >= CONF_SMOKE):
                    box_area = (x2 - x1) * (y2 - y1)
                    if box_area / max(1, H * W) >= MIN_BOX_AREA_RATIO:
                        roi_boxes.append([x1, y1, x2, y2])
                        boxes_data.append({
                            "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                            "confidence": conf,
                            "class": cls_name
                        })

        # CLIP 장면 분류
        scene_analysis = None
        final_label = "no_fire"
        confidence = 0

        if has_fire or has_smoke:
            roi, roi_coords = crop_context_roi(frame, roi_boxes)
            scene_analysis = classify_scene_with_clip(roi)
            final_label = scene_analysis["scene_type"]
            confidence = scene_analysis["confidence"] * 100

        # 어노테이션 이미지
        annotated_image_b64 = None

        if has_fire or has_smoke:
            box_list = [[b['x1'], b['y1'], b['x2'], b['y2'], b['confidence'], b['class']]
                        for b in boxes_data]
            annotated = draw_annotations(frame, box_list, scene_analysis, final_label)
            _, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
            annotated_image_b64 = base64.b64encode(buffer).decode('utf-8')

        # 응답
        response = {
            "status": final_label,
            "has_fire": has_fire,
            "has_smoke": has_smoke,
            "confidence": confidence,
            "boxes": boxes_data,
            "scene_analysis": scene_analysis,
            "annotated_image": annotated_image_b64
        }

        return jsonify(response), 200

    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500


# ========================
# 서버 실행
# ========================
if __name__ == '__main__':
    import sys
    
    print("=" * 60)
    print("🔥 BOOL AI Server - Fire Detection Service")
    print("=" * 60)
    print(f"Python: {sys.version}")
    print(f"YOLO Model: {YOLO_MODEL_PATH}")
    print(f"CLIP Model: openai/clip-vit-base-patch32")
    print(f"Device: {CLIP_DEVICE}")
    print("=" * 60)
    
    # 모델 로딩 (Segmentation fault 방지를 위해 try-except)
    try:
        load_models()
        print("✅ 모든 모델 로딩 완료!")
    except Exception as e:
        print(f"❌ 모델 로딩 실패: {e}")
        print("\n⚠️  Python 3.13 호환성 문제일 수 있습니다.")
        print("해결 방법:")
        print("1. Python 3.11 또는 3.12 사용 권장")
        print("2. 또는 가상환경에서 Python 버전 확인")
        sys.exit(1)

    print("=" * 60)
    print("🚀 Flask 서버 시작 중...")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5001, debug=False)
