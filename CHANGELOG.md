# 변경 사항 (Changelog)

## [2025-11-02] - API 정리 및 문서 수정

### 🗑️ 삭제된 기능

#### 1. 대피소 (Shelters) 기능 삭제
- **엔티티 삭제**: `src/database/entities/shelter.entity.ts`
- **테이블 삭제**: `shelters` 테이블 (PostgreSQL)
- **API 엔드포인트 삭제**: `GET /api/shelters`
- **이유**: 프로젝트 범위를 핵심 기능에 집중하기 위함

#### 2. 문의사항 (Inquiries) 기능 삭제
- **엔티티 삭제**: `src/database/entities/inquiry.entity.ts`
- **테이블 삭제**: `inquiries` 테이블 (PostgreSQL)
- **API 엔드포인트 삭제**:
  - `POST /api/inquiries` (문의 등록)
  - `GET /api/inquiries` (문의 목록)
- **이유**: 프로젝트 범위를 핵심 기능에 집중하기 위함

#### 3. User 엔티티 정리
- **삭제된 관계**: `inquiries` OneToMany 관계
- **파일 수정**: `src/database/entities/user.entity.ts`

#### 4. 데이터베이스 모듈 정리
- **파일 수정**: `src/database/database.module.ts`
- **삭제된 import**: `Shelter`, `Inquiry`
- **삭제된 entities**: TypeORM entities 배열에서 제거

---

### 📝 API 문서 수정

#### 1. API URL 통일
**변경 전:**
- `/api/user/profile`
- `/api/user/rank`
- `/api/user/password`

**변경 후:**
- `/api/users/profile`
- `/api/users/rank`
- `/api/users/password`

**이유**: 컨트롤러 실제 구현과 일치시키기 위함

#### 2. 추가된 API 문서화
- `PATCH /api/users/profile` - 프로필 수정
- `GET /api/users/rank` - 내 등급 정보 (응답에 allRanks 포함)
- `GET /api/station/statistics` - 소방서 통계 조회

#### 3. HTTP 메서드 수정
- 회원 탈퇴: `POST /api/users/deactivate` → `DELETE /api/users/deactivate`
- 신고 상태 변경: `PUT /api/station/reports/:id/status` → `PATCH /api/station/reports/:id/status`

#### 4. 서버 주소 수정
**변경 전:**
- Backend: `http://localhost:5001`
- 포트 혼동 있음

**변경 후:**
- Backend API (NestJS): `http://localhost:3000`
- AI Server (Flask): `http://localhost:5001`
- 명확한 구분

---

### 📄 수정된 문서 파일

#### 1. `/bool_ai_server/API_문서.md`
- ✅ API URL 통일 (`/api/user/*` → `/api/users/*`)
- ✅ 대피소 섹션 삭제
- ✅ 문의사항 섹션 삭제
- ✅ 중복된 등급 시스템 섹션 삭제
- ✅ API 번호 재정렬 (1-17)
- ✅ React Native 예제 코드 수정
- ✅ 서버 실행 가이드 추가 (Backend + AI Server)

#### 2. `/bool_ai_server/프론트엔드_연동가이드.md`
- ✅ 서버 주소 수정 (`5001` → `3000`)
- ✅ API URL 수정 (`/api/user/*` → `/api/users/*`)
- ✅ 대피소 조회 섹션 삭제
- ✅ 문의사항 섹션 삭제
- ✅ 등급 API 응답 형식 수정
- ✅ API 개수 수정 (18개 → 17개)
- ✅ axios 설정 예제 수정

#### 3. `/bool_ai_server/프론트엔드_질문_답변.md`
- ✅ Q3 답변 수정 (미구현으로 변경)
- ✅ API 목록 업데이트
- ✅ API URL 수정
- ✅ 변경사항 섹션 추가
- ✅ 서버 실행 방법 명확화

---

### ✅ 현재 API 목록 (총 17개)

#### 🔐 인증 (6개)
1. `POST /api/auth/register` - 회원가입
2. `POST /api/auth/login` - 로그인
3. `POST /api/auth/find-email` - 이메일 찾기
4. `POST /api/auth/reset-password` - 비밀번호 재설정
5. `POST /api/auth/station/register` - 소방서 등록
6. `POST /api/auth/station/login` - 소방서 로그인

#### 👤 사용자 (5개)
7. `GET /api/users/profile` - 프로필 조회
8. `PATCH /api/users/profile` - 프로필 수정
9. `POST /api/users/password` - 비밀번호 변경
10. `DELETE /api/users/deactivate` - 회원 탈퇴
11. `GET /api/users/rank` - 내 등급 정보

#### 🔥 화재 감지 (1개)
12. `POST /api/reports/detect` - 화재 감지 및 신고

#### 📋 신고 내역 (2개)
13. `GET /api/reports/my` - 내 신고 내역
14. `GET /api/reports/:id` - 신고 상세

#### 🚒 소방서 대시보드 (3개)
15. `GET /api/station/reports` - 모든 신고 내역
16. `PATCH /api/station/reports/:id/status` - 신고 상태 변경
17. `GET /api/station/statistics` - 통계 조회

---

### 🎯 핵심 기능 (유지)

프로젝트는 다음 5가지 핵심 기능에 집중:

1. **회원 인증 시스템**
   - 일반 사용자 및 소방서 회원가입/로그인
   - JWT 기반 인증
   - 이메일 찾기, 비밀번호 재설정

2. **화재 감지 및 신고**
   - YOLOv8 + CLIP 기반 AI 화재 감지
   - 화재 유형 분류 (wildfire, urban_fire, industrial_fire)
   - 위치 정보 및 날씨 정보 저장

3. **포인트 및 등급 시스템**
   - 위험도 기반 포인트 적립 (5-30점)
   - 11단계 등급 시스템 (소방사 → 소방총감)
   - 자동 등급 업그레이드

4. **신고 내역 관리**
   - 사용자별 신고 내역 조회
   - 신고 상세 정보 (좌표, 이미지, 날씨 등)
   - 전송 상태 표시

5. **소방서 대시보드**
   - 모든 신고 내역 조회
   - 신고 상태 관리 (pending, dispatched, resolved)
   - 통계 조회 (화재 유형별, 상태별)

---

### 🔄 마이그레이션 가이드

#### 프론트엔드 개발자가 수정해야 할 부분:

1. **API URL 변경**
   ```typescript
   // 변경 전
   GET /api/user/profile
   GET /api/user/rank
   POST /api/detect

   // 변경 후
   GET /api/users/profile
   GET /api/users/rank
   POST /api/reports/detect
   ```

2. **서버 주소 변경**
   ```typescript
   // 변경 전
   const API_URL = 'http://192.168.x.x:5001';

   // 변경 후
   const API_URL = 'http://192.168.x.x:3000';
   ```

3. **등급 API 응답 형식 변경**
   ```typescript
   // 변경 전
   {
     current_rank: { name: "소방교", min_points: 100 },
     user_points: 150
   }

   // 변경 후
   {
     currentRank: "소방교",
     currentPoints: 150,
     nextRank: "소방장",
     pointsToNextRank: 150,
     allRanks: [...]
   }
   ```

4. **삭제된 API 제거**
   - 대피소 관련 코드 삭제
   - 문의사항 관련 코드 삭제

---

### 🧪 테스트 체크리스트

#### Backend
- [x] 엔티티 파일 삭제 확인
- [x] 데이터베이스 테이블 삭제 확인
- [x] 컴파일 오류 없음 확인
- [ ] 서버 실행 테스트
- [ ] API 엔드포인트 테스트

#### 문서
- [x] API_문서.md 수정
- [x] 프론트엔드_연동가이드.md 수정
- [x] 프론트엔드_질문_답변.md 수정
- [x] CHANGELOG.md 작성

#### 프론트엔드 (해야 할 작업)
- [ ] API URL 변경
- [ ] 서버 주소 변경
- [ ] 삭제된 기능 제거
- [ ] 통합 테스트

---

### 📞 문의

변경사항에 대한 문의는 백엔드 팀에게 연락하세요.

**주요 변경 이유:**
- 프로젝트 범위를 핵심 기능에 집중
- API 문서와 실제 구현 일치
- 유지보수 편의성 향상
