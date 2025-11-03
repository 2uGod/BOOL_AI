#!/usr/bin/env python3
"""
Test client for Fire Detection API
"""
import os
import sys
import argparse
import requests
import base64
import json
from pathlib import Path


API_URL = "http://localhost:5000"


def test_health():
    """서버 상태 확인"""
    print("🏥 Testing server health...")
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Server is healthy")
            data = response.json()
            print(json.dumps(data, indent=2))
            return True
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Is it running?")
        print(f"   Try: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_detect_file(image_path, save_annotated=False):
    """파일 업로드 방식으로 화재 감지 테스트"""
    if not os.path.exists(image_path):
        print(f"❌ Image file not found: {image_path}")
        return None

    print(f"\n🔥 Testing fire detection on: {image_path}")
    print("-" * 60)

    try:
        with open(image_path, 'rb') as f:
            files = {'file': f}
            params = {'annotate': 'true'} if save_annotated else {}

            print("📤 Uploading image...")
            response = requests.post(
                f"{API_URL}/detect",
                files=files,
                params=params,
                timeout=30
            )

        if response.status_code == 200:
            result = response.json()
            print("✅ Detection successful!")
            print("-" * 60)

            # 결과 출력
            print(f"🎯 Status: {result['status'].upper()}")
            print(f"🔥 Has Fire: {result['has_fire']}")
            print(f"💨 Has Smoke: {result['has_smoke']}")

            if result['boxes']:
                print(f"\n📦 Detected {len(result['boxes'])} objects:")
                for i, box in enumerate(result['boxes'], 1):
                    print(f"   {i}. {box['class']} (conf: {box['confidence']:.2f})")
                    print(f"      Box: [{box['x1']}, {box['y1']}, {box['x2']}, {box['y2']}]")

            if result.get('scene_analysis'):
                scene = result['scene_analysis']
                print(f"\n🎨 Scene Analysis:")
                print(f"   Type: {scene['scene_type']}")
                print(f"   Confidence: {scene['confidence']:.2f}")
                print(f"   Wildfire prob: {scene['wildfire_prob']:.2f}")
                print(f"   Urban prob: {scene['urban_prob']:.2f}")
                print(f"   Industrial prob: {scene['industrial_prob']:.2f}")

            # 어노테이션 이미지 저장
            if save_annotated and result.get('annotated_image'):
                image_name = Path(image_path).stem
                output_path = f"{image_name}_annotated.jpg"

                img_data = base64.b64decode(result['annotated_image'])
                with open(output_path, 'wb') as f:
                    f.write(img_data)

                print(f"\n💾 Annotated image saved: {output_path}")

            return result
        else:
            print(f"❌ Detection failed with status code: {response.status_code}")
            print(response.text)
            return None

    except Exception as e:
        print(f"❌ Error during detection: {e}")
        return None


def test_detect_base64(image_path, save_annotated=False):
    """Base64 인코딩 방식으로 화재 감지 테스트"""
    if not os.path.exists(image_path):
        print(f"❌ Image file not found: {image_path}")
        return None

    print(f"\n🔥 Testing fire detection (base64) on: {image_path}")
    print("-" * 60)

    try:
        # 이미지를 base64로 인코딩
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')

        payload = {
            'image': image_data,
            'annotate': save_annotated
        }

        print("📤 Sending base64 encoded image...")
        response = requests.post(
            f"{API_URL}/detect",
            json=payload,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            print("✅ Detection successful!")
            print(f"🎯 Status: {result['status'].upper()}")
            return result
        else:
            print(f"❌ Detection failed with status code: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Error during detection: {e}")
        return None


def interactive_mode():
    """대화형 테스트 모드"""
    print("\n" + "=" * 60)
    print("🔥 Fire Detection API - Interactive Test Mode")
    print("=" * 60)

    # 서버 상태 확인
    if not test_health():
        return

    while True:
        print("\n" + "-" * 60)
        print("Options:")
        print("  1. Test with image file")
        print("  2. Test with base64 encoding")
        print("  3. Check server health")
        print("  q. Quit")
        print("-" * 60)

        choice = input("Select option: ").strip().lower()

        if choice == 'q':
            print("👋 Goodbye!")
            break
        elif choice == '1':
            image_path = input("Enter image path: ").strip()
            save = input("Save annotated image? (y/n): ").strip().lower() == 'y'
            test_detect_file(image_path, save_annotated=save)
        elif choice == '2':
            image_path = input("Enter image path: ").strip()
            test_detect_base64(image_path)
        elif choice == '3':
            test_health()
        else:
            print("❌ Invalid option")


def main():
    parser = argparse.ArgumentParser(
        description="Test client for Fire Detection API"
    )
    parser.add_argument(
        'image',
        nargs='?',
        help='Path to test image'
    )
    parser.add_argument(
        '--url',
        default='http://localhost:5000',
        help='API server URL (default: http://localhost:5000)'
    )
    parser.add_argument(
        '--save-annotated',
        action='store_true',
        help='Save annotated image'
    )
    parser.add_argument(
        '--base64',
        action='store_true',
        help='Use base64 encoding instead of file upload'
    )
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run in interactive mode'
    )

    args = parser.parse_args()

    # API URL 설정
    global API_URL
    API_URL = args.url.rstrip('/')

    # 대화형 모드
    if args.interactive:
        interactive_mode()
        return

    # 이미지 경로가 제공되지 않은 경우
    if not args.image:
        print("🏥 Checking server health...")
        test_health()
        print("\nUsage:")
        print("  python test_client.py <image_path>")
        print("  python test_client.py --interactive")
        print("\nExamples:")
        print("  python test_client.py fire_test.jpg")
        print("  python test_client.py fire_test.jpg --save-annotated")
        print("  python test_client.py fire_test.jpg --base64")
        return

    # 이미지 테스트
    if args.base64:
        test_detect_base64(args.image, save_annotated=args.save_annotated)
    else:
        test_detect_file(args.image, save_annotated=args.save_annotated)


if __name__ == '__main__':
    main()
