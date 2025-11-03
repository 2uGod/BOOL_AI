"""
User Management Routes
사용자 정보 관리, 비밀번호 변경, 회원 탈퇴
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database.models import db, User
from datetime import datetime

users_bp = Blueprint('users', __name__, url_prefix='/api/users')


def get_current_user_id():
    """현재 로그인한 사용자 ID 반환"""
    identity = get_jwt_identity()
    if str(identity).startswith('station_'):
        return None
    return identity


@users_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """프로필 조회"""
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "User only"}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify(user.to_dict()), 200


@users_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """프로필 수정"""
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "User only"}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.json

    # 수정 가능한 필드
    if 'name' in data:
        user.name = data['name']
    if 'phone' in data:
        user.phone = data['phone']
    if 'address' in data:
        user.address = data['address']
    if 'location_consent' in data:
        user.location_consent = data['location_consent']
    if 'camera_consent' in data:
        user.camera_consent = data['camera_consent']
    if 'notification_consent' in data:
        user.notification_consent = data['notification_consent']

    user.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify({
        "message": "Profile updated successfully",
        "user": user.to_dict()
    }), 200


@users_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """
    비밀번호 변경

    Request:
    {
        "current_password": "old123",
        "new_password": "new123",
        "new_password_confirm": "new123"
    }
    """
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "User only"}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.json

    # 필수 필드 확인
    if not all(k in data for k in ['current_password', 'new_password', 'new_password_confirm']):
        return jsonify({"error": "All fields are required"}), 400

    # 현재 비밀번호 확인
    if not user.check_password(data['current_password']):
        return jsonify({"error": "Current password is incorrect"}), 400

    # 새 비밀번호 확인
    if data['new_password'] != data['new_password_confirm']:
        return jsonify({"error": "New passwords do not match"}), 400

    # 비밀번호 길이 확인
    if len(data['new_password']) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    # 비밀번호 변경
    user.set_password(data['new_password'])
    db.session.commit()

    return jsonify({"message": "Password changed successfully"}), 200


@users_bp.route('/deactivate', methods=['POST'])
@jwt_required()
def deactivate_account():
    """
    회원 탈퇴

    Request:
    {
        "password": "password123",
        "reason": "더 이상 필요하지 않아서"
    }
    """
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "User only"}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.json

    # 비밀번호 확인
    if not data.get('password'):
        return jsonify({"error": "Password is required"}), 400

    if not user.check_password(data['password']):
        return jsonify({"error": "Password is incorrect"}), 400

    # 계정 비활성화 (실제 삭제하지 않음)
    user.is_active = False
    user.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify({"message": "Account deactivated successfully"}), 200


@users_bp.route('/consents', methods=['PUT'])
@jwt_required()
def update_consents():
    """
    동의 설정 업데이트

    Request:
    {
        "location_consent": true,
        "camera_consent": true,
        "notification_consent": false
    }
    """
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "User only"}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.json

    if 'location_consent' in data:
        user.location_consent = data['location_consent']
    if 'camera_consent' in data:
        user.camera_consent = data['camera_consent']
    if 'notification_consent' in data:
        user.notification_consent = data['notification_consent']

    db.session.commit()

    return jsonify({
        "message": "Consent settings updated",
        "consents": {
            "location_consent": user.location_consent,
            "camera_consent": user.camera_consent,
            "notification_consent": user.notification_consent
        }
    }), 200
