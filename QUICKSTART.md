# 🚀 Quick Start Guide

## 빠른 시작 (5분 안에 시작하기)

### 1️⃣ 의존성 설치

```bash
cd ~/Desktop/Bool_final

# 가상환경 생성
python3 -m venv venv

# 가상환경 활성화
source venv/bin/activate  # macOS/Linux

# 패키지 설치
pip install -r requirements.txt
```

### 2️⃣ 서버 실행

**방법 1: 직접 실행**
```bash
python app.py
```

**방법 2: 스크립트 사용**
```bash
./start.sh
```

서버가 `http://localhost:5000` 에서 실행됩니다.

### 3️⃣ 테스트

**새 터미널 열고:**

```bash
cd ~/Desktop/Bool_final
source venv/bin/activate

# 서버 상태 확인
python test_client.py

# 이미지로 테스트 (이미지 파일 필요)
python test_client.py /path/to/fire_image.jpg --save-annotated

# 대화형 모드
python test_client.py --interactive
```

### 4️⃣ API 호출 예제

**cURL로 테스트:**
```bash
curl -X POST http://localhost:5000/detect \
  -F "file=@test_image.jpg" \
  | jq .
```

**Python으로 호출:**
```python
import requests

with open("fire_test.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:5000/detect",
        files={"file": f}
    )
    result = response.json()
    print(result['status'])  # wildfire, urban_fire, industrial_fire, no_fire
```

## 📱 React Native에서 사용하기

```typescript
const detectFire = async (imageUri: string) => {
  const formData = new FormData();
  formData.append('file', {
    uri: imageUri,
    type: 'image/jpeg',
    name: 'fire.jpg',
  });

  const response = await fetch('http://YOUR_IP:5000/detect', {
    method: 'POST',
    body: formData,
  });

  const result = await response.json();
  console.log(result.status);  // wildfire, urban_fire, etc.
};
```

**주의:** React Native에서는 `localhost` 대신 실제 IP 주소를 사용하세요!

### 내 IP 확인하기:
```bash
# macOS/Linux
ifconfig | grep "inet " | grep -v 127.0.0.1

# 예: 192.168.1.100 같은 IP를 찾으세요
```

## ⚙️ 설정 변경

`config.py` 파일을 수정하세요:

```python
# 감지 임계값 조정
CONF_FIRE = 0.50   # 높이면 false positive 감소
CONF_SMOKE = 0.45  # 낮추면 더 많이 감지

# ROI 확대 비율
ROI_SCALE = 1.6    # 주변 컨텍스트 영역 크기
```

## 🐛 문제 해결

### CUDA 메모리 부족
```python
# app.py에서 강제로 CPU 사용
CLIP_DEVICE = "cpu"
```

### 모델 로딩 실패
```bash
# best_2.pt 파일 확인
ls models/best_2.pt

# 원본에서 다시 복사
cp /Users/leeyushin/Bool_Ai/best_2.pt models/
```

### 포트 충돌 (5000번 포트 이미 사용 중)
```python
# config.py 수정
PORT = 5001  # 다른 포트 사용
```

## 📊 응답 형식

```json
{
  "status": "wildfire",
  "has_fire": true,
  "has_smoke": true,
  "boxes": [
    {
      "x1": 120, "y1": 80, "x2": 350, "y2": 280,
      "confidence": 0.89,
      "class": "fire"
    }
  ],
  "scene_analysis": {
    "scene_type": "wildfire",
    "wildfire_prob": 0.78,
    "urban_prob": 0.15,
    "industrial_prob": 0.07,
    "confidence": 0.78
  },
  "timestamp": 1698765432.123
}
```

## 🎯 다음 단계

1. **프로덕션 배포**: Gunicorn + Nginx 사용
2. **인증 추가**: JWT 또는 API Key
3. **데이터베이스**: 감지 결과 저장 (PostgreSQL, MongoDB)
4. **모니터링**: Prometheus + Grafana
5. **도커화**: Docker Compose로 배포 간소화

---

더 자세한 내용은 `README.md`를 참고하세요!
