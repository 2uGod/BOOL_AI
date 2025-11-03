"""
Image processing utilities for Fire Detection API
"""
import cv2
import numpy as np
import base64
from PIL import Image
from io import BytesIO


def decode_image(image_data, from_base64=False):
    """
    이미지 데이터를 OpenCV 형식으로 디코딩

    Args:
        image_data: bytes or base64 string
        from_base64: base64 인코딩된 데이터인지 여부

    Returns:
        numpy.ndarray: BGR format image
    """
    if from_base64:
        image_data = base64.b64decode(image_data)

    nparr = np.frombuffer(image_data, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    return image


def encode_image(image, format='jpg', quality=90):
    """
    OpenCV 이미지를 base64로 인코딩

    Args:
        image: numpy.ndarray (BGR format)
        format: 'jpg' or 'png'
        quality: JPEG 품질 (1-100)

    Returns:
        str: base64 encoded image string
    """
    if format.lower() == 'jpg':
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        _, buffer = cv2.imencode('.jpg', image, encode_param)
    else:
        _, buffer = cv2.imencode('.png', image)

    return base64.b64encode(buffer).decode('utf-8')


def resize_image(image, max_size=1920):
    """
    이미지를 최대 크기로 리사이즈 (비율 유지)

    Args:
        image: numpy.ndarray
        max_size: 최대 너비/높이

    Returns:
        numpy.ndarray: resized image
    """
    h, w = image.shape[:2]

    if max(h, w) <= max_size:
        return image

    if w > h:
        new_w = max_size
        new_h = int(h * (max_size / w))
    else:
        new_h = max_size
        new_w = int(w * (max_size / h))

    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return resized


def validate_image(image):
    """
    이미지 유효성 검사

    Args:
        image: numpy.ndarray

    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if image is None:
        return False, "Image is None"

    if not isinstance(image, np.ndarray):
        return False, "Image is not numpy array"

    if len(image.shape) != 3:
        return False, "Image must be 3-channel (BGR)"

    h, w = image.shape[:2]
    if h < 10 or w < 10:
        return False, "Image too small (minimum 10x10)"

    if h > 10000 or w > 10000:
        return False, "Image too large (maximum 10000x10000)"

    return True, None


def pil_to_cv2(pil_image):
    """
    PIL Image를 OpenCV format으로 변환

    Args:
        pil_image: PIL.Image

    Returns:
        numpy.ndarray: BGR format
    """
    # RGB -> BGR
    rgb = np.array(pil_image)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    return bgr


def cv2_to_pil(cv2_image):
    """
    OpenCV image를 PIL Image로 변환

    Args:
        cv2_image: numpy.ndarray (BGR)

    Returns:
        PIL.Image: RGB format
    """
    # BGR -> RGB
    rgb = cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(rgb)
    return pil_image
