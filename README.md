# 🔥 Bool_final - Fire Detection API Server

Flask API server for real-time fire detection using YOLOv8 and CLIP models.

## 🎯 Features

- **YOLOv8** for fire/smoke detection
- **CLIP** for scene classification (wildfire vs urban fire vs industrial fire)
- **REST API** for easy integration with mobile/web apps
- **Real-time processing** with GPU acceleration (CUDA support)
- **Annotated image output** with bounding boxes and labels

## 🏗️ Architecture

```
User Image → YOLO Detection → CLIP Classification → Result
                ↓                    ↓
           Fire/Smoke?          Wildfire/Urban/Industrial?
```

### Detection Pipeline

1. **YOLO Stage**: Detects fire and smoke objects in the image
2. **ROI Extraction**: Crops context region around detected fire/smoke
3. **CLIP Stage**: Classifies the scene type based on environmental context
4. **Result**: Returns fire type classification and bounding boxes

### Scene Types

- `wildfire`: Fire in forest/vegetation areas
- `urban_fire`: Fire in buildings/roads/urban areas
- `industrial_fire`: Fire in factories/industrial areas
- `no_fire`: No fire detected

## 📁 Project Structure

```
Bool_final/
├── app.py                 # Flask API server
├── models/
│   └── best_2.pt         # YOLOv8 fire detection model
├── utils/
│   ├── __init__.py
│   └── image_processing.py  # Image utilities
├── test_images/          # Test images directory
├── test_client.py        # API test client
├── requirements.txt      # Python dependencies
└── README.md
```

## 🚀 Installation

### 1. Create Virtual Environment

```bash
cd ~/Desktop/Bool_final
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. GPU Support (Optional)

For CUDA GPU acceleration:

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## 🎮 Usage

### Start Server

```bash
python app.py
```

Server will start at `http://localhost:5000`

### API Endpoints

#### 1. Health Check

```bash
GET /
GET /health
```

Response:
```json
{
  "status": "running",
  "service": "Fire Detection API",
  "version": "1.0.0",
  "models": {
    "yolo": "best_2.pt",
    "clip": "openai/clip-vit-base-patch32"
  },
  "device": "cuda"
}
```

#### 2. Fire Detection

```bash
POST /detect
```

**Request (multipart/form-data):**

```bash
curl -X POST http://localhost:5000/detect \
  -F "file=@test_image.jpg" \
  -F "annotate=true"
```

**Request (JSON with base64):**

```bash
curl -X POST http://localhost:5000/detect \
  -H "Content-Type: application/json" \
  -d '{
    "image": "base64_encoded_image_string",
    "annotate": true
  }'
```

**Response:**

```json
{
  "status": "wildfire",
  "has_fire": true,
  "has_smoke": true,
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
    "urban_prob": 0.15,
    "industrial_prob": 0.07,
    "confidence": 0.78
  },
  "annotated_image": "base64_encoded_annotated_image",
  "timestamp": 1698765432.123
}
```

## 🧪 Testing

### Using Test Client

```bash
python test_client.py path/to/test_image.jpg
```

### Using cURL

```bash
# Test with image file
curl -X POST http://localhost:5000/detect \
  -F "file=@fire_test.jpg" \
  -F "annotate=true" \
  | jq .

# Save annotated image
python test_client.py fire_test.jpg --save-annotated
```

### Using Python

```python
import requests

# Upload image
with open("fire_test.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:5000/detect", files=files)
    result = response.json()

print(f"Status: {result['status']}")
print(f"Has Fire: {result['has_fire']}")
print(f"Scene Type: {result['scene_analysis']['scene_type']}")
```

## 📱 Integration with React Native

```typescript
// FireDetectionApp example
const detectFire = async (imageUri: string) => {
  const formData = new FormData();
  formData.append('file', {
    uri: imageUri,
    type: 'image/jpeg',
    name: 'fire.jpg',
  });

  const response = await fetch('http://YOUR_SERVER_IP:5000/detect', {
    method: 'POST',
    body: formData,
  });

  const result = await response.json();

  if (result.status !== 'no_fire') {
    console.log(`Fire detected: ${result.status}`);
    console.log(`Confidence: ${result.scene_analysis.confidence}`);
  }
};
```

## ⚙️ Configuration

Edit `app.py` to adjust detection parameters:

```python
# Detection thresholds
CONF_FIRE = 0.50        # Fire detection confidence (0-1)
CONF_SMOKE = 0.45       # Smoke detection confidence (0-1)

# ROI extraction
ROI_SCALE = 1.6         # ROI expansion scale
ROI_DOWN_EXTRA = 0.6    # Downward extension ratio

# Filtering
MIN_BOX_AREA_RATIO = 0.005  # Minimum box area ratio
```

## 🖥️ System Requirements

### Minimum

- Python 3.8+
- 4GB RAM
- CPU: Intel i5 or equivalent

### Recommended

- Python 3.10+
- 8GB+ RAM
- GPU: NVIDIA with 4GB+ VRAM (CUDA support)
- CUDA 11.8+

## 📊 Performance

| Device | FPS | Latency |
|--------|-----|---------|
| CPU (Intel i7) | ~2-3 | ~500ms |
| GPU (RTX 3060) | ~15-20 | ~50ms |
| GPU (RTX 4090) | ~30-40 | ~25ms |

## 🐛 Troubleshooting

### CUDA Out of Memory

Reduce batch size or use CPU:

```python
CLIP_DEVICE = "cpu"  # Force CPU usage
```

### Model Not Found

Ensure `best_2.pt` is in the `models/` directory:

```bash
ls models/best_2.pt
```

### Slow Inference

1. Check device: GPU should be used automatically if available
2. Reduce image size in preprocessing
3. Lower detection confidence thresholds

## 📝 API Response Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request (invalid image) |
| 500 | Server Error |
| 501 | Not Implemented |

## 🔐 Security Notes

- Add authentication for production use
- Implement rate limiting
- Validate file uploads
- Use HTTPS in production

## 📜 License

MIT License

## 🤝 Contributing

Feel free to submit issues and pull requests!

## 📞 Contact

For questions or support, please open an issue on GitHub.

---

Built with ❤️ using YOLOv8 and CLIP
