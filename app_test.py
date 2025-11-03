"""
Bool_final API - 테스트용 (AI 모델 제외)
"""
import os
from datetime import datetime, timedelta

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)
from werkzeug.security import generate_password_hash, check_password_hash

# ========================
# Flask App 초기화
# ========================
app = Flask(__name__)
CORS(app)

# ========================
# 설정
# ========================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bool_fire.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'test-secret-key'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)

db = SQLAlchemy(app)
jwt = JWTManager(app)

# ========================
# 데이터베이스 모델
# ========================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    rank = db.Column(db.String(20), default='소방사')
    rank_points = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)

# ========================
# API
# ========================
@app.route('/', methods=['GET'])
@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "running",
        "service": "Bool Fire Detection API (Test Mode)",
        "version": "2.0.0-test",
        "ai_models": "disabled (test mode)"
    }), 200

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json

    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "이미 존재하는 이메일입니다"}), 409

    user = User(
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        name=data['name'],
        phone=data['phone']
    )

    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))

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
    data = request.json

    user = User.query.filter_by(email=data['email']).first()

    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({"error": "이메일 또는 비밀번호가 잘못되었습니다"}), 401

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        "message": "로그인 성공",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "rank": user.rank
        },
        "access_token": access_token
    }), 200

@app.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"error": "사용자를 찾을 수 없습니다"}), 404

    return jsonify({
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "phone": user.phone,
        "rank": user.rank,
        "rank_points": user.rank_points
    }), 200

@app.route('/api/detect', methods=['POST'])
@jwt_required()
def detect_fire():
    """테스트용 화재 감지 (AI 없이 더미 데이터 반환)"""
    return jsonify({
        "status": "wildfire",
        "has_fire": True,
        "has_smoke": True,
        "confidence": 85.5,
        "message": "TEST MODE - AI models disabled",
        "boxes": [],
        "scene_analysis": {
            "scene_type": "wildfire",
            "confidence": 0.85
        }
    }), 200

# ========================
# DB 초기화
# ========================
def init_db():
    with app.app_context():
        db.create_all()
        print("✅ Database initialized")

# ========================
# 서버 실행
# ========================
if __name__ == '__main__':
    init_db()

    print("=" * 60)
    print("🧪 Bool_final - TEST MODE (AI Models Disabled)")
    print("=" * 60)
    print("Database: SQLite (bool_fire.db)")
    print("Port: 5001")
    print("=" * 60)

    app.run(host='0.0.0.0', port=5001, debug=False)
