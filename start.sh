#!/bin/bash

echo "🔥 Bool_final Fire Detection API Server"
echo "========================================"

# Python 3.11 또는 3.12 사용 (3.13은 호환성 문제 가능)
if command -v python3.11 &> /dev/null; then
    PYTHON_CMD=python3.11
    echo "✅ Python 3.11 사용: $(python3.11 --version)"
elif command -v python3.12 &> /dev/null; then
    PYTHON_CMD=python3.12
    echo "✅ Python 3.12 사용: $(python3.12 --version)"
else
    PYTHON_CMD=python3
    echo "⚠️  Python 3.11/3.12를 찾을 수 없어 python3 사용"
    echo "   Python 3.13은 Segmentation fault 발생 가능"
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment with $PYTHON_CMD..."
    $PYTHON_CMD -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# 현재 Python 버전 확인
PYTHON_VERSION=$(python --version 2>&1)
echo "📌 가상환경 Python: $PYTHON_VERSION"

# Python 3.13 경고
if [[ "$PYTHON_VERSION" == *"3.13"* ]]; then
    echo ""
    echo "⚠️  경고: Python 3.13 사용 중입니다!"
    echo "   Segmentation fault 발생 시 Python 3.11/3.12 사용 권장"
    echo "   재생성: ./recreate_venv.sh"
    echo ""
fi

# Check if dependencies are installed
if ! python -c "import flask" 2>/dev/null; then
    echo "📥 Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
fi

# 환경 변수 설정 (멀티스레딩 충돌 방지)
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1

# Start server
echo "🚀 Starting Flask server..."
python app.py
