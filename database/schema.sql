-- Bool_final Database Schema
-- PostgreSQL

-- 사용자 테이블
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    address TEXT,
    rank VARCHAR(20) DEFAULT '소방사',  -- 소방 등급
    rank_points INT DEFAULT 0,  -- 등급 점수
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,

    -- 동의 정보
    location_consent BOOLEAN DEFAULT FALSE,
    camera_consent BOOLEAN DEFAULT FALSE,
    notification_consent BOOLEAN DEFAULT FALSE
);

-- 소방서 테이블
CREATE TABLE fire_stations (
    id SERIAL PRIMARY KEY,
    station_code VARCHAR(20) UNIQUE NOT NULL,  -- 기관 코드
    station_name VARCHAR(100) NOT NULL,  -- 기관명
    email VARCHAR(255) UNIQUE NOT NULL,  -- @fire.go.kr
    password_hash VARCHAR(255) NOT NULL,
    jurisdiction TEXT NOT NULL,  -- 관할 지역
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- 화재 신고 테이블
CREATE TABLE fire_reports (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE SET NULL,

    -- 위치 정보
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    address TEXT NOT NULL,

    -- 화재 정보
    fire_type VARCHAR(50) NOT NULL,  -- wildfire, urban_fire, industrial_fire
    confidence FLOAT NOT NULL,  -- 위험도 (0-100)
    has_fire BOOLEAN DEFAULT FALSE,
    has_smoke BOOLEAN DEFAULT FALSE,

    -- YOLO 감지 결과
    detection_boxes JSONB,  -- 박스 정보들

    -- CLIP 분석 결과
    scene_analysis JSONB,  -- 장면 분석 상세 정보

    -- 이미지
    original_image_url TEXT,
    annotated_image_url TEXT,

    -- 날씨 정보
    humidity FLOAT,  -- 습도
    wind_direction VARCHAR(20),  -- 풍향
    wind_speed FLOAT,  -- 풍속
    temperature FLOAT,  -- 온도

    -- 신고 상태
    status VARCHAR(20) DEFAULT 'pending',  -- pending, confirmed, dispatched, resolved
    transmission_status VARCHAR(20) DEFAULT 'success',  -- success, failed

    -- 담당 소방서
    assigned_station_id INT REFERENCES fire_stations(id) ON DELETE SET NULL,

    -- 메모
    notes TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

-- 대피소/피난처 테이블
CREATE TABLE shelters (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    type VARCHAR(50) NOT NULL,  -- 소방서, 학교, 공공시설
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    address TEXT NOT NULL,
    capacity INT,  -- 수용 인원
    phone VARCHAR(20),
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 문의/건의사항 테이블
CREATE TABLE inquiries (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',  -- pending, answered
    answer TEXT,
    answered_at TIMESTAMP,
    answered_by VARCHAR(100),  -- 담당자 이름
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 관심 지역 테이블
CREATE TABLE watched_regions (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    region_name VARCHAR(100) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, region_name)
);

-- 소방 등급 정의 테이블
CREATE TABLE fire_ranks (
    id SERIAL PRIMARY KEY,
    rank_name VARCHAR(20) UNIQUE NOT NULL,
    min_points INT NOT NULL,
    icon_url TEXT,
    description TEXT
);

-- 기본 등급 데이터 삽입
INSERT INTO fire_ranks (rank_name, min_points, description) VALUES
('소방사', 0, '화재 신고 시작 단계'),
('소방교', 100, '성실한 신고자'),
('소방장', 300, '활발한 신고 활동'),
('소방위', 600, '모범 신고자'),
('소방경', 1000, '화재 예방 기여자'),
('소방령', 1500, '지역 안전 수호자'),
('소방준감', 2200, '화재 감시 전문가'),
('소방정', 3000, '안전 관리 리더'),
('소방정감', 4000, '화재 예방 마스터'),
('소방감', 5500, '국가 안전 공헌자'),
('소방총감', 7500, '최고 화재 감시자');

-- 기본 대피소 데이터 (예시)
INSERT INTO shelters (name, type, latitude, longitude, address) VALUES
('용인소방서', '소방서', 37.2411, 127.1776, '경기 용인시 처인구 명지로116번길 19'),
('명지대학교', '학교', 37.2380, 127.1898, '경기 용인시 처인구 명지로 116'),
('삼가초등학교', '학교', 37.2589, 127.2012, '경기 용인시 처인구');

-- 인덱스 생성 (성능 최적화)
CREATE INDEX idx_reports_user_id ON fire_reports(user_id);
CREATE INDEX idx_reports_status ON fire_reports(status);
CREATE INDEX idx_reports_created_at ON fire_reports(created_at DESC);
CREATE INDEX idx_reports_location ON fire_reports(latitude, longitude);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_inquiries_user_id ON inquiries(user_id);
CREATE INDEX idx_shelters_location ON shelters(latitude, longitude);
