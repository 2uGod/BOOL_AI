# Bool_final API 문서

CAP.pdf 디자인 기반 화재 감지 및 신고 시스템 API

**Base URL:** `http://localhost:5001` (개발)
**Base URL:** `http://YOUR_IP:5001` (같은 와이파이)

---

## 목차
1. [인증](#인증)
2. [사용자 관리](#사용자-관리)
3. [화재 감지 (핵심)](#화재-감지)
4. [신고 내역](#신고-내역)
5. [소방서 대시보드](#소방서-대시보드)

---

## 인증

### 1. 회원가입

**Endpoint:** `POST /api/auth/register`

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "name": "홍길동",
  "phone": "010-1234-5678",
  "address": "경기 용인시",
  "location_consent": true,
  "camera_consent": true,
  "notification_consent": true
}
```

**Response (201):**
```json
{
  "message": "회원가입 성공",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "홍길동",
    "rank": "소방사"
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJh..."
}
```

### 2. 로그인

**Endpoint:** `POST /api/auth/login`

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "message": "로그인 성공",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "홍길동",
    "rank": "소방교",
    "rank_points": 150
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJh..."
}
```

### 3. 이메일 찾기

**Endpoint:** `POST /api/auth/find-email`

**Request:**
```json
{
  "name": "홍길동",
  "phone": "010-1234-5678"
}
```

**Response (200):**
```json
{
  "message": "Email found",
  "email": "use***@example.com"
}
```

### 4. 비밀번호 재설정

**Endpoint:** `POST /api/auth/reset-password`

**Request:**
```json
{
  "email": "user@example.com",
  "phone": "010-1234-5678",
  "new_password": "newpassword123"
}
```

**Response (200):**
```json
{
  "message": "Password reset successful"
}
```

### 5. 소방서 등록

**Endpoint:** `POST /api/auth/station/register`

**Request:**
```json
{
  "station_code": "6430013",
  "station_name": "충주소방서",
  "email": "chungju@fire.go.kr",
  "password": "password123",
  "jurisdiction": "충청북도 충주시"
}
```

**Response (201):**
```json
{
  "message": "소방서 등록 완료",
  "station": {
    "id": 1,
    "station_name": "충주소방서",
    "email": "chungju@fire.go.kr"
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJh..."
}
```

### 6. 소방서 로그인

**Endpoint:** `POST /api/auth/station/login`

**Request:**
```json
{
  "email": "chungju@fire.go.kr",
  "password": "password123"
}
```

---

## 사용자 관리

### 7. 프로필 조회

**Endpoint:** `GET /api/users/profile`

**Headers:** `Authorization: Bearer {access_token}`

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "홍길동",
  "phone": "010-1234-5678",
  "address": "경기 용인시",
  "rank": "소방교",
  "rank_points": 150,
  "location_consent": true,
  "camera_consent": true,
  "notification_consent": true
}
```

### 8. 프로필 수정

**Endpoint:** `PATCH /api/users/profile`

**Headers:** `Authorization: Bearer {access_token}`

**Request:**
```json
{
  "name": "홍길동",
  "phone": "010-1234-5678",
  "address": "경기 용인시",
  "locationConsent": true,
  "cameraConsent": true,
  "notificationConsent": true
}
```

**Response (200):**
```json
{
  "message": "프로필이 업데이트되었습니다",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "홍길동",
    "phone": "010-1234-5678",
    "address": "경기 용인시",
    "rank": "소방교",
    "rankPoints": 150
  }
}
```

### 9. 비밀번호 변경

**Endpoint:** `POST /api/users/password`

**Headers:** `Authorization: Bearer {access_token}`

**Request:**
```json
{
  "current_password": "oldpassword",
  "new_password": "newpassword",
  "new_password_confirm": "newpassword"
}
```

**Response (200):**
```json
{
  "message": "비밀번호가 변경되었습니다"
}
```

### 10. 회원 탈퇴

**Endpoint:** `DELETE /api/users/deactivate`

**Headers:** `Authorization: Bearer {access_token}`

**Request:**
```json
{
  "password": "password123"
}
```

**Response (200):**
```json
{
  "message": "회원 탈퇴가 완료되었습니다"
}
```

---

## 화재 감지

### 11. 내 등급 정보

**Endpoint:** `GET /api/users/rank`

**Headers:** `Authorization: Bearer {access_token}`

**Response (200):**
```json
{
  "currentRank": "소방교",
  "currentPoints": 150,
  "nextRank": "소방장",
  "pointsToNextRank": 150,
  "allRanks": [
    { "name": "소방사", "minPoints": 0 },
    { "name": "소방교", "minPoints": 100 },
    { "name": "소방장", "minPoints": 300 },
    { "name": "소방위", "minPoints": 600 },
    { "name": "소방경", "minPoints": 1000 },
    { "name": "소방령", "minPoints": 1500 },
    { "name": "소방준감", "minPoints": 2200 },
    { "name": "소방정", "minPoints": 3000 },
    { "name": "소방정감", "minPoints": 4000 },
    { "name": "소방감", "minPoints": 5500 },
    { "name": "소방총감", "minPoints": 7500 }
  ]
}
```

---

## 화재 감지

### 12. 화재 감지 및 신고 ⭐ (핵심!)

**Endpoint:** `POST /api/detect`

**Headers:** `Authorization: Bearer {access_token}`

**Content-Type:** `multipart/form-data`

**Request:**
```
file: (binary image file)
latitude: 37.2380
longitude: 127.1898
address: "경기 용인시 처인구 명지로 116"
humidity: 45 (optional)
wind_direction: "북풍" (optional)
wind_speed: 2.5 (optional)
```

**React Native 예시:**
```typescript
const formData = new FormData();
formData.append('file', {
  uri: imageUri,
  type: 'image/jpeg',
  name: 'fire.jpg',
});
formData.append('latitude', '37.2380');
formData.append('longitude', '127.1898');
formData.append('address', '경기 용인시');
formData.append('humidity', '45');
formData.append('wind_direction', '북풍');
formData.append('wind_speed', '2.5');

const response = await fetch('http://192.168.0.10:5001/api/detect', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${accessToken}`,
  },
  body: formData,
});
```

**Response (200):**
```json
{
  "status": "wildfire",
  "has_fire": true,
  "has_smoke": true,
  "confidence": 85.5,
  "boxes": [
    {
      "x1": 120,
      "y1": 80,
      "x2": 350,
      "y2": 280,
      "confidence": 0.89,
      "class": "fire"
    }
  ],
  "scene_analysis": {
    "scene_type": "wildfire",
    "wildfire_prob": 0.78,
    "urban_prob": 0.22,
    "confidence": 0.78
  },
  "annotated_image": "base64_encoded_image_string...",
  "timestamp": "2025-10-30T14:23:15.123456",
  "points_earned": 30,
  "new_rank": "소방교"
}
```

**화재가 감지되지 않은 경우:**
```json
{
  "status": "no_fire",
  "has_fire": false,
  "has_smoke": false,
  "confidence": 0,
  "boxes": [],
  "scene_analysis": null,
  "annotated_image": null,
  "timestamp": "2025-10-30T14:23:15.123456",
  "points_earned": 0,
  "new_rank": null
}
```

---

## 신고 내역

### 13. 내 신고 내역

**Endpoint:** `GET /api/reports/my`

**Headers:** `Authorization: Bearer {access_token}`

**Response (200):**
```json
{
  "reports": [
    {
      "id": 1,
      "fire_type": "wildfire",
      "confidence": 85.5,
      "address": "경기 용인시",
      "status": "pending",
      "transmission_status": "success",
      "created_at": "2025-10-30T14:23:15.123456",
      "annotated_image": "base64_string..."
    }
  ]
}
```

### 14. 신고 상세

**Endpoint:** `GET /api/reports/{report_id}`

**Headers:** `Authorization: Bearer {access_token}`

**Response (200):**
```json
{
  "id": 1,
  "fire_type": "wildfire",
  "confidence": 85.5,
  "address": "경기 용인시",
  "latitude": 37.2380,
  "longitude": 127.1898,
  "has_fire": true,
  "has_smoke": true,
  "humidity": 45.0,
  "wind_direction": "북풍",
  "wind_speed": 2.5,
  "status": "pending",
  "transmission_status": "success",
  "original_image": "base64_string...",
  "annotated_image": "base64_string...",
  "created_at": "2025-10-30T14:23:15.123456"
}
```

---

## 소방서 대시보드

### 15. 모든 신고 내역 (소방서용)

**Endpoint:** `GET /api/station/reports?status=all`

**Headers:** `Authorization: Bearer {station_access_token}`

**Query Parameters:**
- `status`: `all` | `pending` | `dispatched` | `resolved`

**Response (200):**
```json
{
  "reports": [
    {
      "id": 1,
      "user_name": "홍길동",
      "user_phone": "010-1234-5678",
      "fire_type": "wildfire",
      "confidence": 85.5,
      "address": "경기 용인시",
      "latitude": 37.2380,
      "longitude": 127.1898,
      "humidity": 45.0,
      "wind_direction": "북풍",
      "wind_speed": 2.5,
      "status": "pending",
      "annotated_image": "base64_string...",
      "created_at": "2025-10-30T14:23:15.123456",
      "time_ago": "5 minutes ago"
    }
  ]
}
```

### 16. 신고 상태 변경 (소방서용)

**Endpoint:** `PUT /api/station/reports/{report_id}/status`

**Headers:** `Authorization: Bearer {station_access_token}`

**Request:**
```json
{
  "status": "dispatched"
}
```

**Response (200):**
```json
{
  "message": "상태가 변경되었습니다"
}
```

---

## 헬스 체크

### 17. 서버 상태

**Endpoint:** `GET /` 또는 `GET /health`

**Response (200):**
```json
{
  "status": "running",
  "service": "Bool Fire Detection API",
  "version": "2.0.0",
  "models": {
    "yolo": "best_2.pt",
    "clip": "openai/clip-vit-base-patch32"
  },
  "device": "cuda"
}
```

---

## 에러 응답

모든 에러는 다음 형식으로 반환됩니다:

```json
{
  "error": "에러 메시지"
}
```

**Status Codes:**
- `200` - 성공
- `201` - 생성 성공
- `400` - 잘못된 요청
- `401` - 인증 실패
- `403` - 권한 없음
- `404` - 찾을 수 없음
- `409` - 중복
- `500` - 서버 오류

---

## React Native 연동 예시

```typescript
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_URL = 'http://192.168.0.10:3000';  // 백엔드 서버 IP

// 로그인
const login = async (email: string, password: string) => {
  const response = await fetch(`${API_URL}/api/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ email, password }),
  });

  const data = await response.json();

  if (response.ok) {
    await AsyncStorage.setItem('access_token', data.access_token);
    return data.user;
  } else {
    throw new Error(data.error);
  }
};

// 화재 감지
const detectFire = async (imageUri: string, latitude: number, longitude: number) => {
  const token = await AsyncStorage.getItem('access_token');

  const formData = new FormData();
  formData.append('file', {
    uri: imageUri,
    type: 'image/jpeg',
    name: 'fire.jpg',
  });
  formData.append('latitude', latitude.toString());
  formData.append('longitude', longitude.toString());
  formData.append('address', '경기 용인시');

  const response = await fetch(`${API_URL}/api/detect`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
    },
    body: formData,
  });

  return await response.json();
};

// 내 신고 내역
const getMyReports = async () => {
  const token = await AsyncStorage.getItem('access_token');

  const response = await fetch(`${API_URL}/api/reports/my`, {
    method: 'GET',
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  });

  return await response.json();
};
```

---

## 서버 실행

### Backend Server (NestJS)
```bash
cd ~/Desktop/bool_backend

# 의존성 설치
npm install

# 개발 모드 실행
npm run start:dev

# → http://localhost:3000/api 에서 실행됨
```

### AI Server (Flask)
```bash
cd ~/Desktop/bool_ai_server

# 가상환경 활성화
source venv/bin/activate

# 패키지 설치
pip install -r requirements.txt

# 서버 실행
python app.py

# → http://localhost:5001 에서 실행됨
```

---

## 주의사항

1. **JWT 토큰**: 모든 인증 필요한 API는 `Authorization: Bearer {token}` 헤더 필요
2. **이미지 크기**: 최대 16MB
3. **같은 와이파이**: 로컬 개발 시 컴퓨터와 휴대폰이 같은 와이파이에 연결되어야 함
4. **IP 주소**: React Native에서는 `localhost` 대신 실제 IP 사용 (예: `192.168.0.10:3000`)
5. **두 서버 모두 실행**: Backend(3000)와 AI Server(5001) 모두 실행되어야 함
