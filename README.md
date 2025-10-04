# OCR-TTS 텍스트 음성 안내 시스템

시각장애인을 위한 OCR(광학 문자 인식)과 TTS(텍스트 음성 변환) 기반 텍스트 음성 안내 시스템입니다.

## 🚀 주요 기능

- **이미지에서 텍스트 추출**: OpenCV와 Tesseract OCR을 사용하여 이미지에서 텍스트를 자동 인식
- **큰 글자 최적화**: SCHOOL BUS, 표지판 등 대형 텍스트 인식에 특화된 알고리즘
- **다중 언어 지원**: 한국어, 영어, 일본어, 중국어 등 다양한 언어 지원
- **음성 변환**: 추출된 텍스트를 음성으로 변환하여 재생 (로컬 TTS + Google TTS)
- **GUI 인터페이스**: 사용자 친화적인 그래픽 인터페이스
- **웹캠 지원**: 실시간 웹캠 촬영으로 즉시 텍스트 인식
- **음성 파일 저장**: MP3 형태로 음성 파일 저장 가능
- **지능형 필터링**: 노이즈 제거 및 의미있는 텍스트만 추출

## 📋 시스템 요구사항

- Python 3.7 이상
- macOS (Homebrew 사용)
- 웹캠 (선택사항)

## 🛠️ 설치 방법

### 1. 저장소 클론
```bash
git clone <repository-url>
cd ocr_tts_reader
```

### 2. 가상환경 생성 및 활성화
```bash
python3 -m venv colab_env
source colab_env/bin/activate  # macOS/Linux
```

### 3. Tesseract OCR 설치
```bash
# macOS
brew install tesseract tesseract-lang

# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-kor

# Windows
# https://github.com/UB-Mannheim/tesseract/wiki 에서 다운로드
```

### 4. Python 패키지 설치
```bash
pip install -r requirements.txt
```

### 5. tkinter 설치 (macOS에서 GUI 사용시)
```bash
# macOS에서 tkinter가 없는 경우
brew install python-tk@3.13
```

## 🎯 사용 방법

### GUI 버전 (추천)
```bash
python ocr_tts_gui.py
```

**GUI 기능:**
- 이미지 파일 업로드
- 웹캠으로 실시간 촬영
- **큰 글자 모드**: SCHOOL BUS, 표지판 등 대형 텍스트에 최적화
- 텍스트 추출 및 편집
- 로컬/Google TTS 음성 재생
- 음성 파일 저장
- 언어 및 OCR 설정 조정
- 지능형 텍스트 필터링

### 콘솔 버전
```bash
# 이미지 파일 직접 처리
python ocr_tts_simple.py image.jpg

# 대화형 모드
python ocr_tts_simple.py
```

**콘솔 기능:**
- 명령행에서 이미지 파일 직접 처리
- 대화형 모드로 사용자 입력 받기
- 웹캠 촬영 및 즉시 처리

## 📁 프로젝트 구조

```
ocr_tts_reader/
├── ocr_tts_gui.py          # GUI 버전 (메인)
├── ocr_tts_simple.py       # 콘솔 버전
├── main.py                 # 기존 실시간 웹캠 버전
├── requirements.txt        # Python 패키지 의존성
├── .vscode/
│   └── settings.json       # VSCode 설정
├── kor.traineddata         # 한국어 OCR 학습 데이터
└── README.md              # 프로젝트 문서
```

## 🔧 주요 라이브러리

- **OpenCV**: 이미지 처리 및 전처리
- **Tesseract OCR**: 광학 문자 인식
- **pyttsx3**: 로컬 TTS 엔진
- **gTTS**: Google Text-to-Speech
- **tkinter**: GUI 인터페이스
- **pygame**: 음성 파일 재생

## ⚙️ 설정 옵션

### OCR 설정
- **언어**: `kor+eng` (한국어+영어), `kor`, `eng`, `jpn`, `chi_sim`
- **페이지 세그멘테이션 모드 (PSM)**:
  - `3`: 완전 자동 페이지 세그멘테이션
  - `6`: 단일 텍스트 블록
  - `8`: 단일 단어
  - `13`: 원시 라인
- **큰 글자 모드**: 
  - OTSU 이진화 사용으로 대형 텍스트 최적화
  - 영어 우선 인식으로 SCHOOL BUS 등 인식률 향상
  - 키워드 기반 필터링으로 노이즈 제거

### TTS 설정
- **속도**: 180 WPM (조정 가능)
- **볼륨**: 0.8 (조정 가능)
- **언어**: 한국어 우선, 시스템 기본값 사용
- **엔진**: 로컬 TTS (pyttsx3) + Google TTS (gTTS)

## 🔍 큰 글자 인식 최적화

이 시스템은 특히 큰 글자 (표지판, SCHOOL BUS 등) 인식에 특화되어 있습니다:

### 주요 최적화 기법
1. **OTSU 이진화**: 대형 텍스트에 효과적인 이미지 이진화
2. **이미지 확대**: 4배 해상도 향상으로 텍스트 선명도 개선
3. **영어 우선 인식**: SCHOOL, BUS 등 키워드 우선 처리
4. **지능형 필터링**: 의미있는 텍스트만 추출하여 노이즈 제거

### 사용 예시
```bash
# 큰 글자 모드로 이미지 처리
python ocr_tts_simple.py bus_image.jpg  # 자동으로 큰 글자 모드 적용
```

## 🎨 사용 예시

### 1. 이미지 파일 처리
```python
from ocr_tts_simple import SimpleOCRTTS

ocr_tts = SimpleOCRTTS()
text = ocr_tts.extract_text("document.jpg")
ocr_tts.speak_text(text)
```

### 2. 웹캠 실시간 처리
```python
import cv2
from ocr_tts_simple import SimpleOCRTTS

ocr_tts = SimpleOCRTTS()
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
cv2.imwrite("temp.jpg", frame)
text = ocr_tts.extract_text("temp.jpg")
```

## 🐛 문제 해결

### Tesseract 경로 오류
```bash
# macOS에서 Tesseract 경로 확인
which tesseract

# Python에서 경로 설정 (필요시)
import pytesseract
pytesseract.pytesseract.tesseract_cmd = '/usr/local/bin/tesseract'
```

### TTS 엔진 오류
- 시스템에 음성 엔진이 설치되어 있는지 확인
- macOS: 시스템 환경설정 > 손쉬운 사용 > 음성

### 웹캠 권한 오류
- 시스템 환경설정 > 보안 및 개인 정보 보호 > 카메라에서 권한 허용

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 👥 개발자

- 찬세 (Chanseo)
- OCR-TTS 시스템 개발

## 🙏 감사의 말

- OpenCV 커뮤니티
- Tesseract OCR 프로젝트
- Python TTS 라이브러리 개발자들

---

**시각장애인을 위한 접근성 향상에 기여하는 프로젝트입니다.**