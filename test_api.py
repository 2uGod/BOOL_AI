#!/usr/bin/env python3
"""API 테스트 스크립트"""
import requests
import json

BASE_URL = "http://localhost:5001"

print("=" * 60)
print("🧪 API 테스트 시작")
print("=" * 60)

# 1. Health Check
print("\n1️⃣ Health Check")
response = requests.get(f"{BASE_URL}/health")
print(f"Status: {response.status_code}")
print(json.dumps(response.json(), indent=2, ensure_ascii=False))

# 2. 회원가입
print("\n2️⃣ 회원가입")
register_data = {
    "email": "testuser@example.com",
    "password": "password123",
    "name": "홍길동",
    "phone": "010-9999-8888"
}
response = requests.post(f"{BASE_URL}/api/auth/register", json=register_data)
print(f"Status: {response.status_code}")
result = response.json()
print(json.dumps(result, indent=2, ensure_ascii=False))

if response.status_code == 201:
    access_token = result['access_token']
    print(f"\n✅ Access Token: {access_token[:50]}...")

    # 3. 프로필 조회
    print("\n3️⃣ 프로필 조회 (JWT 인증)")
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{BASE_URL}/api/user/profile", headers=headers)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

    # 4. 화재 감지 테스트 (더미)
    print("\n4️⃣ 화재 감지 API (테스트 모드)")
    response = requests.post(f"{BASE_URL}/api/detect", headers=headers)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

# 5. 로그인
print("\n5️⃣ 로그인")
login_data = {
    "email": "testuser@example.com",
    "password": "password123"
}
response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
print(f"Status: {response.status_code}")
result = response.json()
print(json.dumps(result, indent=2, ensure_ascii=False))

# 로그인 성공 시 추가 테스트 실행
if response.status_code == 200:
    access_token = result['access_token']
    print(f"\n✅ Access Token: {access_token[:50]}...")

    # 6. 프로필 조회
    print("\n6️⃣ 프로필 조회 (JWT 인증)")
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{BASE_URL}/api/user/profile", headers=headers)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

    # 7. 화재 감지 테스트 (더미)
    print("\n7️⃣ 화재 감지 API (테스트 모드)")
    response = requests.post(f"{BASE_URL}/api/detect", headers=headers)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

print("\n" + "=" * 60)
print("✅ 모든 테스트 완료!")
print("=" * 60)
