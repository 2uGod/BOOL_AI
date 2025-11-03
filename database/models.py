"""
Database Models using SQLAlchemy ORM
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """사용자 모델"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text)
    rank = db.Column(db.String(20), default='소방사')
    rank_points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)

    # 동의 정보
    location_consent = db.Column(db.Boolean, default=False)
    camera_consent = db.Column(db.Boolean, default=False)
    notification_consent = db.Column(db.Boolean, default=False)

    # 관계
    reports = db.relationship('FireReport', backref='user', lazy=True)
    inquiries = db.relationship('Inquiry', backref='user', lazy=True)
    watched_regions = db.relationship('WatchedRegion', backref='user', lazy=True)

    def set_password(self, password):
        """비밀번호 해싱"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """비밀번호 확인"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """딕셔너리 변환"""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'phone': self.phone,
            'address': self.address,
            'rank': self.rank,
            'rank_points': self.rank_points,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'location_consent': self.location_consent,
            'camera_consent': self.camera_consent,
            'notification_consent': self.notification_consent
        }


class FireStation(db.Model):
    """소방서 모델"""
    __tablename__ = 'fire_stations'

    id = db.Column(db.Integer, primary_key=True)
    station_code = db.Column(db.String(20), unique=True, nullable=False)
    station_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    jurisdiction = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # 관계
    assigned_reports = db.relationship('FireReport', backref='assigned_station', lazy=True)

    def set_password(self, password):
        """비밀번호 해싱"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """비밀번호 확인"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """딕셔너리 변환"""
        return {
            'id': self.id,
            'station_code': self.station_code,
            'station_name': self.station_name,
            'email': self.email,
            'jurisdiction': self.jurisdiction,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class FireReport(db.Model):
    """화재 신고 모델"""
    __tablename__ = 'fire_reports'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # 위치 정보
    latitude = db.Column(db.Numeric(10, 8), nullable=False)
    longitude = db.Column(db.Numeric(11, 8), nullable=False)
    address = db.Column(db.Text, nullable=False)

    # 화재 정보
    fire_type = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    has_fire = db.Column(db.Boolean, default=False)
    has_smoke = db.Column(db.Boolean, default=False)

    # 감지 결과 (JSON)
    detection_boxes = db.Column(db.JSON)
    scene_analysis = db.Column(db.JSON)

    # 이미지
    original_image_url = db.Column(db.Text)
    annotated_image_url = db.Column(db.Text)

    # 날씨 정보
    humidity = db.Column(db.Float)
    wind_direction = db.Column(db.String(20))
    wind_speed = db.Column(db.Float)
    temperature = db.Column(db.Float)

    # 상태
    status = db.Column(db.String(20), default='pending')
    transmission_status = db.Column(db.String(20), default='success')

    # 담당 소방서
    assigned_station_id = db.Column(db.Integer, db.ForeignKey('fire_stations.id'))

    # 메모
    notes = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)

    def to_dict(self):
        """딕셔너리 변환"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'user_phone': self.user.phone if self.user else None,
            'latitude': float(self.latitude),
            'longitude': float(self.longitude),
            'address': self.address,
            'fire_type': self.fire_type,
            'confidence': self.confidence,
            'has_fire': self.has_fire,
            'has_smoke': self.has_smoke,
            'detection_boxes': self.detection_boxes,
            'scene_analysis': self.scene_analysis,
            'original_image_url': self.original_image_url,
            'annotated_image_url': self.annotated_image_url,
            'humidity': self.humidity,
            'wind_direction': self.wind_direction,
            'wind_speed': self.wind_speed,
            'temperature': self.temperature,
            'status': self.status,
            'transmission_status': self.transmission_status,
            'assigned_station_id': self.assigned_station_id,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }


class Shelter(db.Model):
    """대피소/피난처 모델"""
    __tablename__ = 'shelters'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    latitude = db.Column(db.Numeric(10, 8), nullable=False)
    longitude = db.Column(db.Numeric(11, 8), nullable=False)
    address = db.Column(db.Text, nullable=False)
    capacity = db.Column(db.Integer)
    phone = db.Column(db.String(20))
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        """딕셔너리 변환"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'latitude': float(self.latitude),
            'longitude': float(self.longitude),
            'address': self.address,
            'capacity': self.capacity,
            'phone': self.phone,
            'is_available': self.is_available
        }


class Inquiry(db.Model):
    """문의/건의사항 모델"""
    __tablename__ = 'inquiries'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')
    answer = db.Column(db.Text)
    answered_at = db.Column(db.DateTime)
    answered_by = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        """딕셔너리 변환"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'title': self.title,
            'content': self.content,
            'status': self.status,
            'answer': self.answer,
            'answered_at': self.answered_at.isoformat() if self.answered_at else None,
            'answered_by': self.answered_by,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class WatchedRegion(db.Model):
    """관심 지역 모델"""
    __tablename__ = 'watched_regions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    region_name = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Numeric(10, 8), nullable=False)
    longitude = db.Column(db.Numeric(11, 8), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        """딕셔너리 변환"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'region_name': self.region_name,
            'latitude': float(self.latitude),
            'longitude': float(self.longitude),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class FireRank(db.Model):
    """소방 등급 모델"""
    __tablename__ = 'fire_ranks'

    id = db.Column(db.Integer, primary_key=True)
    rank_name = db.Column(db.String(20), unique=True, nullable=False)
    min_points = db.Column(db.Integer, nullable=False)
    icon_url = db.Column(db.Text)
    description = db.Column(db.Text)

    def to_dict(self):
        """딕셔너리 변환"""
        return {
            'id': self.id,
            'rank_name': self.rank_name,
            'min_points': self.min_points,
            'icon_url': self.icon_url,
            'description': self.description
        }
