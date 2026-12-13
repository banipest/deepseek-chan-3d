# 딥시크쨩 3D 모션 플레이그라운드

[English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

**라이브 체험:** https://banipest.github.io/deepseek-chan-3d/  
**제작기:** [블로그 (한국어)](https://banipest.com/posts/deepseek-chan-3d/) · [MAKING_OF.md (EN)](MAKING_OF.md)

<p align="center">
  <a href="https://banipest.github.io/deepseek-chan-3d/">
    <img src="assets/hero.webp" alt="딥시크쨩 3D 모션 데모" width="520" />
  </a>
</p>

새로 출시된 **GPT-6.3 Astra의 3D 모델링 성능을 테스트**하기 위해 Blender Python(`bpy`)과 Three.js만으로 **100% 코드로 제작한 3D 애니 치비 캐릭터(딥시크쨩)**와 제자리 걷기·뛰기 인터랙티브 프로토타입입니다.

## 주요 특징

- **100% 코드 기반 3D 모델링 (`bpy`)**: 3면도 레퍼런스를 보며 반복 대조·보정하여 제작했습니다. 2단 셀 셰이딩, 진한 남색 반전 메시(Inverted Hull) 2D 외곽선, 다층 웨이브 머리카락, 연속 주름 메이드 헤드밴드, 고래 귀·꼬리, 시크한 지토메(ジト目) 눈매와 치비 옆선을 구현했습니다.
- **제자리 3단계 모션 (`Idle` / `Walk` / `Run`)**: 16개 본 리그로 호흡·깜빡임·걷기·뛰기 루프를 위상 동기화해 부드럽게 블렌딩하며, 머리카락·치마·꼬리 흔들림까지 반영했습니다.
- **미니멀 와이어프레임 프로토타입 뷰어 (Three.js)**:
  - 캐릭터는 화면 중앙 제자리에 고정된 채 중심→포인터 벡터 방향으로 부드럽게 회전합니다.
  - 중심에서의 거리에 따라 **Idle → Walk → Run** 상태와 재생 속도가 연속적으로 바뀝니다.
  - **자동 시선 추적**: 정지 상태에서는 고개(`Head` 본)와 눈동자(셰이더 UV 시프트)가 포인터를 따라가고, 이동 중에는 회전 방향을 자연스럽게 선행 주시합니다.
  - **실제 3D 회전·확대/축소**: 월드 공간 스크롤 와이어프레임 바닥 그리드, 동심원 리티클, 실시간 3D 벡터 화살표와 함께 자유롭게 카메라를 돌리고 확대할 수 있습니다.
- **독립 실행 및 경량화**: Draco 압축 GLB와 로컬 동봉 Three.js·Draco WASM 디코더를 사용해 외부 CDN 없이 빠르게 열립니다.

## 조작 방법

| 환경 | 동작 | 조작 |
|---|---|---|
| **PC** | 걷기 / 뛰기 & 시선 | 마우스 커서 이동 (중심에서 멀수록 빠름) |
| **PC** | 카메라 회전 | 마우스 좌/우 드래그 |
| **PC** | 확대 / 축소 | 마우스 휠 |
| **PC** | 카메라 초기화 | 더블클릭 |
| **모바일** | 걷기 / 뛰기 & 시선 | 한 손가락 플로팅 가상 조이스틱 (아무 곳이나 터치 후 밀기) |
| **모바일** | 확대 / 축소 & 회전 | 두 손가락 핀치 및 드래그 |
| **모바일** | 카메라 초기화 | 더블탭 |

## 로컬 실행

```bash
python3 -m http.server 8000 --directory docs
```

브라우저에서 `http://127.0.0.1:8000/`을 열면 바로 실행됩니다.

## 저장소 구조

```text
├── docs/                        # GitHub Pages용 정적 웹 앱
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   ├── deepseek-locomotion.glb  # Draco 압축 3D 모델 + Idle/Walk/Run
│   └── vendor/                  # Three.js + GLTFLoader + DRACOLoader 동봉본
├── scripts/                     # Blender Python(bpy) 모델링·리깅 스크립트
├── README.md                    # English
├── README.ko.md                 # 한국어
├── README.ja.md                 # 日本語
├── README.zh-CN.md              # 简体中文
├── README.zh-TW.md              # 繁體中文
└── LICENSE
```

## 라이선스

본 저장소의 코드와 생성된 3D 에셋은 [MIT 라이선스](LICENSE)를 따릅니다. `docs/vendor/` 내 서드파티 라이브러리(Three.js MIT, Draco Apache-2.0)는 각 원본 라이선스를 유지합니다.
