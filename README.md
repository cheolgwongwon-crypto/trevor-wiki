# 📚 트래버위키 — Trevor Wiki

**권은우(권팝) × 트래버**가 만든 '트래버 시리즈'와 그 주변 이야기를 담은
**오프라인 단일 HTML 멀티 문서 위키**입니다. (나무위키 `#00a495` 감성)

> 🧑‍💻 **12살 개발자 권팝(권은우)** × 🤖 AI 어시스턴트 트래버 —
> 닌텐도 DS / DSi · PSP 홈브루 게임, 자작 운영체제(EUNWOO-OS), 조합형 한글 폰트(TrevorJohab),
> PyPI 패키지(`typo-typer`)까지 직접 만드는 12살 개발자의 위키입니다.

🌐 **바로 보기 (GitHub Pages)**: <https://cheolgwongwon-crypto.github.io/trevor-wiki/>

## 🎬 영상 갤러리

| 🎞️ **트래버 3D 일상 v2** (20초) | 🌳 **모여봐요 피클의 숲 DS** 공식 트레일러 (60초) |
|---|---|
| [![트래버 3D 일상 미리보기](media/trevor-3d-daily-v2-preview.png)](https://cheolgwongwon-crypto.github.io/trevor-wiki/media/trevor-3d-daily-v2.mp4) | [![모여봐요 피클의 숲 DS 트레일러 썸네일](media/pickle-forest-ds-thumbnail.png)](https://cheolgwongwon-crypto.github.io/trevor-wiki/media/pickle-forest-ds-trailer-16x9.mp4) |
| ▶️ [trevor-3d-daily-v2.mp4](media/trevor-3d-daily-v2.mp4) · [Pages 라이브](https://cheolgwongwon-crypto.github.io/trevor-wiki/media/trevor-3d-daily-v2.mp4) | ▶️ [pickle-forest-ds-trailer-16x9.mp4](media/pickle-forest-ds-trailer-16x9.mp4) · [Pages 라이브](https://cheolgwongwon-crypto.github.io/trevor-wiki/media/pickle-forest-ds-trailer-16x9.mp4) |
| 1280×720 · 30fps · H.264 + AAC(BGM) | 1920×1080 · 30fps · H.264 + AAC |
| **100% 순수 Python SDF 레이마칭 — AI 영상 생성 0%** | 닌텐도 Direct 스타일 자막 · 《TrevorJohab Town》 픽셀 폰트 |

### 🎞️ 트래버 3D 일상 v2 (20초)

- **100% 순수 Python SDF 레이마칭** (numpy + Pillow + ffmpeg) — **AI 영상 생성 0%**.
  거리 함수(SDF) 여러 개를 `smin`으로 합치고 레이마칭으로 600프레임을 한 장 한 장 직접 계산해 렌더링했습니다.
- 4막 구성
  1. **1막** · 민트 ㅌ 트래버 코딩 시작!
  2. **2막** · DSi & 금붕어 -2어 구경 중...
  3. **3막** · BUILD OK! 황금 로고 번쩍!
  4. **4막** · 오늘도 조합 완료! 안녕~
- 자막은 《TrevorJohab Town》 픽셀 폰트로 직접 그렸고, 렌더 스크립트는 [`media/render_trevor_3d_v2.py`](media/render_trevor_3d_v2.py)에 있습니다.

### 🌳 모여봐요 피클의 숲 DS 공식 트레일러 (60초)

- 닌텐도 DSi 홈브루 《모여봐요 피클의 숲 DS》 **v1.1.1** 공식 트레일러 — 닌텐도 Direct 스타일 구성.
- 도입 카드 + 10개 씬: 도착(노란 막차) → 3D 마을(곡면 지평선 롤링 로그 3D) → 14자음 피클 친구들(연못 낚시 · `-2어` · 황금 420 붕어) → 밤과 420 등대 → 별빛 축제(제1–5장) → 420 등대 너머 비밀 섬(제6–8장 확장팩) → 420 아일랜드 → 15번째 전설 피클 'ㅃ 빠밤' 각성 → TRUE ENDING → 피클 도감 15/15.
- 순수 C99 + **4KB 조합형(Johab) 한글 엔진**, 화이트 DSi 홈브루.
- 원본 게임 저장소: [pickle-forest-ds](https://github.com/cheolgwongwon-crypto/pickle-forest-ds)

## 📖 파일 구성

| 파일 | 설명 |
|---|---|
| `index.html` | 위키 본체 — 4.66 MiB 단일 HTML (15문서 · 250각주 · 72장 이미지 · 《TrevorJohab Town》 픽셀 폰트 base64 내장) |
| `media/trevor-3d-daily-v2.mp4` | 트래버 3D 일상 20초 애니메이션 (1280×720 · 30fps) |
| `media/trevor-3d-daily-v2-preview.png` | 위 영상 미리보기 이미지 (480×270) |
| `media/render_trevor_3d_v2.py` | 위 영상 렌더 스크립트 (순수 Python SDF 레이마칭) |
| `media/pickle-forest-ds-trailer-16x9.mp4` | 모여봐요 피클의 숲 DS 공식 트레일러 60초 (1920×1080 · 30fps) |
| `media/pickle-forest-ds-thumbnail.png` | 위 트레일러 썸네일 (1280×720) |
| `README.md` | 이 안내문 |

`index.html` 하나만 받아서 브라우저로 열어도 인터넷 없이 그대로 동작합니다.
헤더의 **🔤 기본** 버튼으로 내장 픽셀 폰트(《TrevorJohab Town》) ↔ 시스템 폰트를 오갈 수 있습니다.

## 담긴 문서 (15편)

| 문서 | 한 줄 소개 |
|---|---|
| **TREVOR PET** | 민트 ㅌ 다락방 다마고치 — 닌텐도 DS / PSP (v1.0.0 → v1.5.0) |
| **DERBY DS** | 800m 잔디 경마 시뮬레이터 (DS) |
| **DERBY PSP** | DERBY DS의 PSP 이식판 |
| **TREVOR BEAT DS** | 칩튠 음악 게임 (v1.0.0 → v1.1.2) |
| **EUNWOO-OS** | DS(Fuzix + bash) · x86 베어메탈 ring 0 자작 OS |
| **TREVOR MENU** | TTDS풍 홈브루 런처 |
| **OMEK** | OMEK DS — 15×15 오목 게임 (v1.0.0 → v1.1.1) |
| **BUG CSI DS** | 앱 심사(페이퍼플리즈식) 시뮬레이션 게임 |
| **TREVOR TOWN DS** | 14자음 피클들의 자율 도시 건설 게임 (v1.0.0 → v1.1.0) |
| **모여봐요 피클의 숲 DS** | 놀동숲식 곡면 지평선 롤링 로그 3D 마을 이야기 — 확장팩 「420 등대 너머의 비밀 섬」 (v1.0.0 → v1.1.1) |
| **조합(Johab) 엔진 & TTF** | 4KB 조합형 한글 11,172자 엔진 + 픽셀 TTF 《TrevorJohab》 |
| **-2어** | 어항 속 공식 마스코트 |
| **권팝(권은우)** | 12살 개발자 프로필 · 연표 |
| **트래버** | AI 어시스턴트 트래버 |
| **닌텐도 DS 게임 퀄리티가 높은 이유** | 여담 · 6가지 |

## 특징

- 나무위키 스타일 문서 UI — 라이트/다크 테마, 목차, 각주 팝업, 하이퍼링크 히스토리, 취소선, 검색, 이미지 확대
- 《TrevorJohab Town》 픽셀 폰트를 `@font-face`(base64)로 내장
- 실제 DSi 실기 사진·프리뷰 스크린샷 72장 내장
- 단일 파일 오프라인 동작 (외부 요청 0개)

## 관련 GitHub 저장소

- [trevor-pet-ds](https://github.com/cheolgwongwon-crypto/trevor-pet-ds)
- [trevor-town-ds](https://github.com/cheolgwongwon-crypto/trevor-town-ds)
- [omek-ds](https://github.com/cheolgwongwon-crypto/omek-ds)
- [bug-csi-ds](https://github.com/cheolgwongwon-crypto/bug-csi-ds)
- [trevor-beat-ds](https://github.com/cheolgwongwon-crypto/trevor-beat-ds)
- [eunwoo-os-ds](https://github.com/cheolgwongwon-crypto/eunwoo-os-ds) · [eunwoo-os-x86](https://github.com/cheolgwongwon-crypto/eunwoo-os-x86)
- [trevor-johab-font](https://github.com/cheolgwongwon-crypto/trevor-johab-font)
- [pickle-forest-ds](https://github.com/cheolgwongwon-crypto/pickle-forest-ds) — 모여봐요 피클의 숲 DS
- [pickle-forest-py](https://github.com/cheolgwongwon-crypto/pickle-forest-py) — 피클의 숲 파이썬 ctypes + tkinter 팩 (v1.0.1)
- [trevor-wiki-ds](https://github.com/cheolgwongwon-crypto/trevor-wiki-ds) — 이 위키를 닌텐도 DSi 앱으로 옮긴 판
- [trevor-ds-arcade](https://github.com/cheolgwongwon-crypto/trevor-ds-arcade) — WebAssembly 웹 아케이드

## 안내

개인 연락처·이메일·학교·거주지 등 민감한 개인정보는 담지 않았습니다.
권은우(권팝)의 나이(12살, 2026년 12월 기준)는 본인이 직접 밝힌 내용을 근거로 적었습니다.
