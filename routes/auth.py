"""
Authentication Routes
회원가입, 로그인, 비밀번호 찾기 등
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from database.models import db, User, FireStation
from datetime import datetime
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


def validate_email(email):
    """이메일 형식 검증"""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """비밀번호 검증 (최소 8자)"""
    return len(password) >= 8


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    일반 사용자 회원가입

    Request:
    {
        "email": "user@example.com",
        "password": "password123",
        "name": "홍길동",
        "phone": "010-1234-5678",
        "address": "서울시 강남구",
        "location_consent": true,
        "camera_consent": true,
        "notification_consent": true
    }
    """
    try:
        data = request.json

        # 필수 필드 검증
        required_fields = ['email', 'password', 'name', 'phone']
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"{field} is required"}), 400

        # 이메일 형식 검증
        if not validate_email(data['email']):
            return jsonify({"error": "Invalid email format"}), 400

        # 비밀번호 검증
        if not validate_password(data['password']):
            return jsonify({"error": "Password must be at least 8 characters"}), 400

        # 중복 이메일 확인
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({"error": "Email already registered"}), 409

        # 사용자 생성
        user = User(
            email=data['email'],
            name=data['name'],
            phone=data['phone'],
            address=data.get('address', ''),
            location_consent=data.get('location_consent', False),
            camera_consent=data.get('camera_consent', False),
            notification_consent=data.get('notification_consent', False)
        )
        user.set_password(data['password'])

        db.session.add(user)
        db.session.commit()

        # JWT 토큰 생성
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)

        return jsonify({
            "message": "User registered successfully",
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    로그인

    Request:
    {
        "email": "user@example.com",
        "password": "password123"
    }
    """
    try:
        data = request.json

        if not data.get('email') or not data.get('password'):
            return jsonify({"error": "Email and password are required"}), 400

        # 사용자 찾기
        user = User.query.filter_by(email=data['email']).first()

        if not user or not user.check_password(data['password']):
            return jsonify({"error": "Invalid email or password"}), 401

        if not user.is_active:
            return jsonify({"error": "Account is deactivated"}), 403

        # 마지막 로그인 시간 업데이트
        user.last_login = datetime.utcnow()
        db.session.commit()

        # JWT 토큰 생성
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)

        return jsonify({
            "message": "Login successful",
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@auth_bp.route('/station/register', methods=['POST'])
def register_station():
    """
    소방서 등록

    Request:
    {
        "station_code": "6430013",
        "station_name": "충주소방서",
        "email": "chungju@fire.go.kr",
        "password": "password123",
        "jurisdiction": "충청북도 충주시"
    }
    """
    try:
        data = request.json

        # 필수 필드 검증
        required_fields = ['station_code', 'station_name', 'email', 'password', 'jurisdiction']
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"{field} is required"}), 400

        # @fire.go.kr 이메일 확인
        if not data['email'].endswith('@fire.go.kr'):
            return jsonify({"error": "Only @fire.go.kr emails are allowed"}), 400

        # 중복 확인
        existing_station = FireStation.query.filter(
            (FireStation.station_code == data['station_code']) |
            (FireStation.email == data['email'])
        ).first()

        if existing_station:
            return jsonify({"error": "Station code or email already registered"}), 409

        # 소방서 생성
        station = FireStation(
            station_code=data['station_code'],
            station_name=data['station_name'],
            email=data['email'],
            jurisdiction=data['jurisdiction']
        )
        station.set_password(data['password'])

        db.session.add(station)
        db.session.commit()

        # JWT 토큰 생성
        access_token = create_access_token(identity=f"station_{station.id}")
        refresh_token = create_refresh_token(identity=f"station_{station.id}")

        return jsonify({
            "message": "Fire station registered successfully",
            "station": station.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@auth_bp.route('/station/login', methods=['POST'])
def station_login():
    """
    소방서 로그인

    Request:
    {
        "email": "chungju@fire.go.kr",
        "password": "password123"
    }
    """
    try:
        data = request.json

        if not data.get('email') or not data.get('password'):
            return jsonify({"error": "Email and password are required"}), 400

        # 소방서 찾기
        station = FireStation.query.filter_by(email=data['email']).first()

        if not station or not station.check_password(data['password']):
            return jsonify({"error": "Invalid email or password"}), 401

        if not station.is_active:
            return jsonify({"error": "Station account is deactivated"}), 403

        # JWT 토큰 생성
        access_token = create_access_token(identity=f"station_{station.id}")
        refresh_token = create_refresh_token(identity=f"station_{station.id}")

        return jsonify({
            "message": "Login successful",
            "station": station.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """토큰 갱신"""
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return jsonify({"access_token": access_token}), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """현재 로그인한 사용자 정보"""
    try:
        identity = get_jwt_identity()

        # 소방서인지 일반 사용자인지 확인
        if str(identity).startswith('station_'):
            station_id = int(identity.split('_')[1])
            station = FireStation.query.get(station_id)
            if not station:
                return jsonify({"error": "Station not found"}), 404
            return jsonify({
                "type": "station",
                "data": station.to_dict()
            }), 200
        else:
            user = User.query.get(identity)
            if not user:
                return jsonify({"error": "User not found"}), 404
            return jsonify({
                "type": "user",
                "data": user.to_dict()
            }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@auth_bp.route('/find-email', methods=['POST'])
def find_email():
    """
    이메일 찾기 (이름 + 전화번호)

    Request:
    {
        "name": "홍길동",
        "phone": "010-1234-5678"
    }
    """
    try:
        data = request.json

        if not data.get('name') or not data.get('phone'):
            return jsonify({"error": "Name and phone are required"}), 400

        user = User.query.filter_by(
            name=data['name'],
            phone=data['phone']
        ).first()

        if not user:
            return jsonify({"error": "User not found"}), 404

        # 이메일 일부 마스킹 (보안)
        email = user.email
        masked_email = email[:3] + "***" + email[email.index('@'):]

        return jsonify({
            "message": "Email found",
            "email": masked_email
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """
    비밀번호 재설정 (이메일 + 전화번호 인증)

    Request:
    {
        "email": "user@example.com",
        "phone": "010-1234-5678",
        "new_password": "newpassword123"
    }
    """
    try:
        data = request.json

        required_fields = ['email', 'phone', 'new_password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"{field} is required"}), 400

        # 비밀번호 검증
        if not validate_password(data['new_password']):
            return jsonify({"error": "Password must be at least 8 characters"}), 400

        # 사용자 확인
        user = User.query.filter_by(
            email=data['email'],
            phone=data['phone']
        ).first()

        if not user:
            return jsonify({"error": "User not found or phone number mismatch"}), 404

        # 비밀번호 변경
        user.set_password(data['new_password'])
        db.session.commit()

        return jsonify({"message": "Password reset successful"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
