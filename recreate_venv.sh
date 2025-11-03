#!/bin/bash

# Python 3.11을 사용하는 새 가상환경 생성 스크립트
# Segmentation fault 문제 해결을 위해 Python 3.11 사용

echo "🔄 Flask AI 서버 가상환경 재생성 중..."
echo "=================================="
echo ""

# 현재 가상환경이 있다면 백업
if [ -d "venv" ]; then
    echo "📦 기존 가상환경 백업 중..."
    mv venv venv_backup_$(date +%Y%m%d_%H%M%S)
fi

# Python 3.11 확인
if command -v python3.11 &> /dev/null; then
    PYTHON_CMD=python3.11
    echo "✅ Python 3.11 발견: $(python3.11 --version)"
elif command -v python3.12 &> /dev/null; then
    PYTHON_CMD=python3.12
    echo "✅ Python 3.12 발견: $(python3.12 --version)"
else
    echo "❌ Python 3.11 또는 3.12를 찾을 수 없습니다."
    echo "설치 방법:"
    echo "  brew install python@3.11"
    exit 1
fi

# 새 가상환경 생성
echo ""
echo "🔨 Python 3.11 가상환경 생성 중..."
$PYTHON_CMD -m venv venv

# 가상환경 활성화
echo "🔌 가상환경 활성화 중..."
source venv/bin/activate

# pip 업그레이드
echo "📦 pip 업그레이드 중..."
pip install --upgrade pip

# 의존성 설치
echo ""
echo "📚 의존성 설치 중..."
pip install -r requirements.txt

echo ""
echo "✅ 가상환경 재생성 완료!"
echo ""
echo "다음 명령으로 서버를 시작하세요:"
echo "  cd bool_ai_server"
echo "  source venv/bin/activate"
echo "  python app.py"


