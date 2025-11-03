"""
Bool_final - 화재 감지 및 신고 시스템
CAP.pdf 디자인 기반 완전 재작성
"""
import os
import time
import base64
from datetime import datetime, timedelta
from io import BytesIO

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager, create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity
)
from werkzeug.security import generate_password_hash, check_password_hash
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
# 설정
# ========================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bool_fire.db'  # 간단하게 SQLite 사용
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

db = SQLAlchemy(app)
jwt = JWTManager(app)

# ========================
# 데이터베이스 모델
# ========================
class User(db.Model):
    """사용자"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text)
    rank = db.Column(db.String(20), default='소방사')
    rank_points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # 동의
    location_consent = db.Column(db.Boolean, default=False)
    camera_consent = db.Column(db.Boolean, default=False)
    notification_consent = db.Column(db.Boolean, default=False)

class FireStation(db.Model):
    """소방서"""
    id = db.Column(db.Integer, primary_key=True)
    station_code = db.Column(db.String(20), unique=True, nullable=False)
    station_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    jurisdiction = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class FireReport(db.Model):
    """화재 신고"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    # 위치
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.Text, nullable=False)

    # 화재 정보
    fire_type = db.Column(db.String(50), nullable=False)  # wildfire, urban_fire
    confidence = db.Column(db.Float, nullable=False)
    has_fire = db.Column(db.Boolean)
    has_smoke = db.Column(db.Boolean)

    # 이미지 (base64)
    original_image = db.Column(db.Text)
    annotated_image = db.Column(db.Text)

    # 날씨
    humidity = db.Column(db.Float)
    wind_direction = db.Column(db.String(20))
    wind_speed = db.Column(db.Float)

    # 상태
    status = db.Column(db.String(20), default='pending')  # pending, dispatched, resolved
    transmission_status = db.Column(db.String(20), default='success')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='reports')

class Shelter(db.Model):
    """대피소"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(50))
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.Text, nullable=False)
    distance = db.Column(db.Float)  # km

class Inquiry(db.Model):
    """문의사항"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    answered_at = db.Column(db.DateTime)

    user = db.relationship('User', backref='inquiries')

# ========================
# AI 모델 로딩
# ========================
print("🔥 Loading YOLO model...")
YOLO_MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "best_2.pt")
yolo_model = YOLO(YOLO_MODEL_PATH)

print("🎨 Loading CLIP model...")
CLIP_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(CLIP_DEVICE)
clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

print(f"✅ Models loaded on {CLIP_DEVICE}")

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

# 소방 등급
RANKS = [
    {'name': '소방사', 'min_points': 0},
    {'name': '소방교', 'min_points': 100},
    {'name': '소방장', 'min_points': 300},
    {'name': '소방위', 'min_points': 600},
    {'name': '소방경', 'min_points': 1000},
    {'name': '소방령', 'min_points': 1500},
    {'name': '소방준감', 'min_points': 2200},
    {'name': '소방정', 'min_points': 3000},
    {'name': '소방정감', 'min_points': 4000},
    {'name': '소방감', 'min_points': 5500},
    {'name': '소방총감', 'min_points': 7500},
]

# ========================
# 유틸리티 함수
# ========================
def calculate_rank(points):
    """점수로 등급 계산"""
    for i in range(len(RANKS) - 1, -1, -1):
        if points >= RANKS[i]['min_points']:
            return RANKS[i]['name']
    return '소방사'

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
# API: 인증
# ========================
@app.route('/api/auth/register', methods=['POST'])
def register():
    """회원가입"""
    data = request.json

    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "이미 존재하는 이메일입니다"}), 409

    user = User(
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        name=data['name'],
        phone=data['phone'],
        address=data.get('address', ''),
        location_consent=data.get('location_consent', False),
        camera_consent=data.get('camera_consent', False),
        notification_consent=data.get('notification_consent', False)
    )

    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=user.id)

    return jsonify({
        "message": "회원가입 성공",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "rank": user.rank
        },
        "access_token": access_token
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    """로그인"""
    data = request.json

    user = User.query.filter_by(email=data['email']).first()

    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({"error": "이메일 또는 비밀번호가 잘못되었습니다"}), 401

    if not user.is_active:
        return jsonify({"error": "비활성화된 계정입니다"}), 403

    access_token = create_access_token(identity=user.id)

    return jsonify({
        "message": "로그인 성공",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "rank": user.rank,
            "rank_points": user.rank_points
        },
        "access_token": access_token
    }), 200

@app.route('/api/auth/station/register', methods=['POST'])
def register_station():
    """소방서 등록"""
    data = request.json

    if not data['email'].endswith('@fire.go.kr'):
        return jsonify({"error": "@fire.go.kr 이메일만 가능합니다"}), 400

    if FireStation.query.filter_by(email=data['email']).first():
        return jsonify({"error": "이미 등록된 소방서입니다"}), 409

    station = FireStation(
        station_code=data['station_code'],
        station_name=data['station_name'],
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        jurisdiction=data['jurisdiction']
    )

    db.session.add(station)
    db.session.commit()

    access_token = create_access_token(identity=f"station_{station.id}")

    return jsonify({
        "message": "소방서 등록 완료",
        "station": {
            "id": station.id,
            "station_name": station.station_name,
            "email": station.email
        },
        "access_token": access_token
    }), 201

@app.route('/api/auth/station/login', methods=['POST'])
def station_login():
    """소방서 로그인"""
    data = request.json

    station = FireStation.query.filter_by(email=data['email']).first()

    if not station or not check_password_hash(station.password_hash, data['password']):
        return jsonify({"error": "이메일 또는 비밀번호가 잘못되었습니다"}), 401

    access_token = create_access_token(identity=f"station_{station.id}")

    return jsonify({
        "message": "로그인 성공",
        "station": {
            "id": station.id,
            "station_name": station.station_name,
            "email": station.email,
            "jurisdiction": station.jurisdiction
        },
        "access_token": access_token
    }), 200

# ========================
# API: 사용자 관리
# ========================
@app.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """프로필 조회"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "사용자를 찾을 수 없습니다"}), 404

    return jsonify({
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "phone": user.phone,
        "address": user.address,
        "rank": user.rank,
        "rank_points": user.rank_points,
        "location_consent": user.location_consent,
        "camera_consent": user.camera_consent,
        "notification_consent": user.notification_consent
    }), 200

@app.route('/api/user/password', methods=['POST'])
@jwt_required()
def change_password():
    """비밀번호 변경"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    data = request.json

    if not check_password_hash(user.password_hash, data['current_password']):
        return jsonify({"error": "현재 비밀번호가 틀렸습니다"}), 400

    if data['new_password'] != data['new_password_confirm']:
        return jsonify({"error": "비밀번호가 일치하지 않습니다"}), 400

    user.password_hash = generate_password_hash(data['new_password'])
    db.session.commit()

    return jsonify({"message": "비밀번호가 변경되었습니다"}), 200

@app.route('/api/user/deactivate', methods=['POST'])
@jwt_required()
def deactivate():
    """회원 탈퇴"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    data = request.json

    if not check_password_hash(user.password_hash, data['password']):
        return jsonify({"error": "비밀번호가 틀렸습니다"}), 400

    user.is_active = False
    db.session.commit()

    return jsonify({"message": "회원 탈퇴가 완료되었습니다"}), 200

# ========================
# API: 화재 감지 (핵심!)
# ========================
@app.route('/api/detect', methods=['POST'])
@jwt_required()
def detect_fire():
    """
    화재 감지 및 신고

    Request (multipart/form-data):
    - file: 이미지 파일
    - latitude: 위도
    - longitude: 경도
    - address: 주소
    - humidity: 습도 (optional)
    - wind_direction: 풍향 (optional)
    - wind_speed: 풍속 (optional)
    """
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        # 이미지 받기
        if 'file' in request.files:
            file = request.files['file']
            image_bytes = file.read()
        else:
            return jsonify({"error": "이미지가 필요합니다"}), 400

        # 위치 정보
        latitude = float(request.form.get('latitude', 0))
        longitude = float(request.form.get('longitude', 0))
        address = request.form.get('address', '')

        # 날씨 정보
        humidity = request.form.get('humidity')
        wind_direction = request.form.get('wind_direction')
        wind_speed = request.form.get('wind_speed')

        # 이미지 디코딩
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({"error": "잘못된 이미지 형식입니다"}), 400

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
        original_image_b64 = None

        if has_fire or has_smoke:
            # 원본 이미지 base64
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
            original_image_b64 = base64.b64encode(buffer).decode('utf-8')

            # 어노테이션 이미지
            box_list = [[b['x1'], b['y1'], b['x2'], b['y2'], b['confidence'], b['class']]
                        for b in boxes_data]
            annotated = draw_annotations(frame, box_list, scene_analysis, final_label)
            _, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
            annotated_image_b64 = base64.b64encode(buffer).decode('utf-8')

            # DB에 신고 저장
            report = FireReport(
                user_id=user.id,
                latitude=latitude,
                longitude=longitude,
                address=address,
                fire_type=final_label,
                confidence=confidence,
                has_fire=has_fire,
                has_smoke=has_smoke,
                original_image=original_image_b64,
                annotated_image=annotated_image_b64,
                humidity=float(humidity) if humidity else None,
                wind_direction=wind_direction,
                wind_speed=float(wind_speed) if wind_speed else None,
                status='pending',
                transmission_status='success'
            )
            db.session.add(report)

            # 등급 점수 추가
            if confidence >= 85:
                points = 30
            elif confidence >= 70:
                points = 20
            elif confidence >= 50:
                points = 10
            else:
                points = 5

            user.rank_points += points
            user.rank = calculate_rank(user.rank_points)

            db.session.commit()

        # 응답
        response = {
            "status": final_label,
            "has_fire": has_fire,
            "has_smoke": has_smoke,
            "confidence": confidence,
            "boxes": boxes_data,
            "scene_analysis": scene_analysis,
            "annotated_image": annotated_image_b64,
            "timestamp": datetime.utcnow().isoformat(),
            "points_earned": points if (has_fire or has_smoke) else 0,
            "new_rank": user.rank if (has_fire or has_smoke) else None
        }

        return jsonify(response), 200

    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

# ========================
# API: 신고 내역
# ========================
@app.route('/api/reports/my', methods=['GET'])
@jwt_required()
def get_my_reports():
    """내 신고 내역"""
    user_id = get_jwt_identity()

    reports = FireReport.query.filter_by(user_id=user_id)\
        .order_by(FireReport.created_at.desc()).all()

    result = []
    for r in reports:
        result.append({
            "id": r.id,
            "fire_type": r.fire_type,
            "confidence": r.confidence,
            "address": r.address,
            "status": r.status,
            "transmission_status": r.transmission_status,
            "created_at": r.created_at.isoformat(),
            "annotated_image": r.annotated_image
        })

    return jsonify({"reports": result}), 200

@app.route('/api/reports/<int:report_id>', methods=['GET'])
@jwt_required()
def get_report_detail(report_id):
    """신고 상세"""
    report = FireReport.query.get(report_id)

    if not report:
        return jsonify({"error": "신고를 찾을 수 없습니다"}), 404

    return jsonify({
        "id": report.id,
        "fire_type": report.fire_type,
        "confidence": report.confidence,
        "address": report.address,
        "latitude": report.latitude,
        "longitude": report.longitude,
        "has_fire": report.has_fire,
        "has_smoke": report.has_smoke,
        "humidity": report.humidity,
        "wind_direction": report.wind_direction,
        "wind_speed": report.wind_speed,
        "status": report.status,
        "transmission_status": report.transmission_status,
        "original_image": report.original_image,
        "annotated_image": report.annotated_image,
        "created_at": report.created_at.isoformat()
    }), 200

# ========================
# API: 소방서 대시보드
# ========================
@app.route('/api/station/reports', methods=['GET'])
@jwt_required()
def get_station_reports():
    """소방서: 모든 신고 내역"""
    identity = get_jwt_identity()

    if not str(identity).startswith('station_'):
        return jsonify({"error": "소방서만 접근 가능합니다"}), 403

    status_filter = request.args.get('status', 'all')

    query = FireReport.query

    if status_filter != 'all':
        query = query.filter_by(status=status_filter)

    reports = query.order_by(FireReport.created_at.desc()).limit(100).all()

    result = []
    for r in reports:
        result.append({
            "id": r.id,
            "user_name": r.user.name if r.user else "알 수 없음",
            "user_phone": r.user.phone if r.user else "",
            "fire_type": r.fire_type,
            "confidence": r.confidence,
            "address": r.address,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "humidity": r.humidity,
            "wind_direction": r.wind_direction,
            "wind_speed": r.wind_speed,
            "status": r.status,
            "annotated_image": r.annotated_image,
            "created_at": r.created_at.isoformat(),
            "time_ago": get_time_ago(r.created_at)
        })

    return jsonify({"reports": result}), 200

@app.route('/api/station/reports/<int:report_id>/status', methods=['PUT'])
@jwt_required()
def update_report_status(report_id):
    """소방서: 신고 상태 변경"""
    identity = get_jwt_identity()

    if not str(identity).startswith('station_'):
        return jsonify({"error": "소방서만 접근 가능합니다"}), 403

    report = FireReport.query.get(report_id)
    if not report:
        return jsonify({"error": "신고를 찾을 수 없습니다"}), 404

    data = request.json
    report.status = data['status']  # pending, dispatched, resolved
    db.session.commit()

    return jsonify({"message": "상태가 변경되었습니다"}), 200

def get_time_ago(dt):
    """시간 경과 표시"""
    now = datetime.utcnow()
    diff = now - dt

    if diff.days > 0:
        return f"{diff.days} days ago"
    elif diff.seconds >= 3600:
        return f"{diff.seconds // 3600} hours ago"
    elif diff.seconds >= 60:
        return f"{diff.seconds // 60} minutes ago"
    else:
        return "just now"

# ========================
# API: 대피소
# ========================
@app.route('/api/shelters', methods=['GET'])
def get_shelters():
    """대피소 목록"""
    latitude = request.args.get('latitude', type=float)
    longitude = request.args.get('longitude', type=float)

    shelters = Shelter.query.all()

    result = []
    for s in shelters:
        # 간단한 거리 계산 (km)
        if latitude and longitude:
            distance = ((s.latitude - latitude)**2 + (s.longitude - longitude)**2)**0.5 * 111
        else:
            distance = 0

        result.append({
            "id": s.id,
            "name": s.name,
            "type": s.type,
            "address": s.address,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "distance": round(distance, 1)
        })

    # 거리순 정렬
    result.sort(key=lambda x: x['distance'])

    return jsonify({"shelters": result}), 200

# ========================
# API: 문의사항
# ========================
@app.route('/api/inquiries', methods=['POST'])
@jwt_required()
def create_inquiry():
    """문의 등록"""
    user_id = get_jwt_identity()
    data = request.json

    inquiry = Inquiry(
        user_id=user_id,
        question=data['question']
    )

    db.session.add(inquiry)
    db.session.commit()

    return jsonify({"message": "문의가 등록되었습니다", "id": inquiry.id}), 201

@app.route('/api/inquiries', methods=['GET'])
@jwt_required()
def get_inquiries():
    """내 문의 목록"""
    user_id = get_jwt_identity()

    inquiries = Inquiry.query.filter_by(user_id=user_id)\
        .order_by(Inquiry.created_at.desc()).all()

    result = []
    for i in inquiries:
        result.append({
            "id": i.id,
            "question": i.question,
            "answer": i.answer,
            "created_at": i.created_at.isoformat(),
            "answered_at": i.answered_at.isoformat() if i.answered_at else None
        })

    return jsonify({"inquiries": result}), 200

# ========================
# API: 등급 시스템
# ========================
@app.route('/api/ranks', methods=['GET'])
def get_ranks():
    """모든 등급 정보"""
    return jsonify({"ranks": RANKS}), 200

@app.route('/api/user/rank', methods=['GET'])
@jwt_required()
def get_my_rank():
    """내 등급 정보"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    # 다음 등급까지 필요한 점수
    current_rank_idx = next((i for i, r in enumerate(RANKS) if r['name'] == user.rank), 0)
    next_rank = RANKS[current_rank_idx + 1] if current_rank_idx < len(RANKS) - 1 else None

    return jsonify({
        "current_rank": user.rank,
        "points": user.rank_points,
        "next_rank": next_rank['name'] if next_rank else None,
        "points_to_next": next_rank['min_points'] - user.rank_points if next_rank else 0
    }), 200

# ========================
# 헬스 체크
# ========================
@app.route('/', methods=['GET'])
@app.route('/health', methods=['GET'])
def health():
    """서버 상태"""
    return jsonify({
        "status": "running",
        "service": "Bool Fire Detection API",
        "version": "2.0.0",
        "models": {
            "yolo": "best_2.pt",
            "clip": "openai/clip-vit-base-patch32"
        },
        "device": CLIP_DEVICE
    }), 200

# ========================
# DB 초기화
# ========================
def init_db():
    """데이터베이스 초기화"""
    with app.app_context():
        db.create_all()

        # 기본 대피소 데이터
        if Shelter.query.count() == 0:
            shelters = [
                Shelter(name="용인소방서", type="소방서",
                       latitude=37.2411, longitude=127.1776,
                       address="경기 용인시 처인구 명지로116번길 19"),
                Shelter(name="명지대학교", type="학교",
                       latitude=37.2380, longitude=127.1898,
                       address="경기 용인시 처인구 명지로 116"),
                Shelter(name="삼가초등학교", type="학교",
                       latitude=37.2589, longitude=127.2012,
                       address="경기 용인시 처인구 삼가동")
            ]
            for s in shelters:
                db.session.add(s)
            db.session.commit()
            print("✅ 기본 대피소 데이터 추가 완료")

# ========================
# 서버 실행
# ========================
if __name__ == '__main__':
    init_db()

    print("=" * 60)
    print("🔥 Bool_final - Fire Detection & Report System")
    print("=" * 60)
    print(f"YOLO Model: {YOLO_MODEL_PATH}")
    print(f"CLIP Model: openai/clip-vit-base-patch32")
    print(f"Device: {CLIP_DEVICE}")
    print(f"Database: SQLite (bool_fire.db)")
    print("=" * 60)

    app.run(host='0.0.0.0', port=5001, debug=True)
