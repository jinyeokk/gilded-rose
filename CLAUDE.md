# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# 전체 테스트 실행
pytest tests/test_gilded_rose.py -v

# 단일 테스트 클래스 실행
pytest tests/test_gilded_rose.py::TestNormalItem -v

# 단일 테스트 실행
pytest tests/test_gilded_rose.py::TestNormalItem::test_normal_item -v

# 커버리지 포함 실행 (pytest.ini의 --cov-report=html 적용)
pytest tests/test_gilded_rose.py
```

> `pytest.ini`에 `pythonpath = .`가 설정되어 있어 루트에서 `gilded_rose` 모듈을 바로 import할 수 있습니다.

---

## 아키텍처

### 핵심 파일

- `gilded_rose.py` — 비즈니스 로직 전체. `ItemUpdater` 전략 패턴, `UPDATER_REGISTRY`, `GildedRose`, `Item`.
- `tests/test_gilded_rose.py` — pytest 기반 테스트 (31개 케이스).

### 비즈니스 규칙

| 아이템 | sell_in | quality |
|---|---|---|
| 일반 아이템 | -1/일 | -1/일, 기한 초과 시 -2/일 |
| Aged Brie | -1/일 | +1/일, 기한 초과 시 +2/일 |
| Backstage passes | -1/일 | >10일: +1 / 6~10일: +2 / 1~5일: +3 / 기한 후: 0 |
| Sulfuras | 불변 | 불변 (항상 80) |
| Conjured | -1/일 | -2/일, 기한 초과 시 -4/일 |

- quality 범위: 0~50 (Sulfuras 제외)
- **`Item` 클래스는 수정 불가** (외부 시스템 의존 가정)

### 신규 아이템 추가 방법

1. `ItemUpdater` 서브클래스 작성
2. `UPDATER_REGISTRY`에 이름 → 인스턴스 등록
3. `GildedRose` 수정 불필요 (OCP)

---

## 리팩터링 계획

진행 상황과 단계별 설계는 아래 문서를 참조합니다.

- 전체 계획: [`docs/plan.md`](docs/plan.md)
- Phase별 설계 문서: [`docs/design/`](docs/design/)

### 브랜치 구조

```
refactoring         초기 셋업 (docs, CLAUDE.md, 원본 코드)
└── phase1          테스트 작성 24개 케이스
    └── phase2      가독성 정리 (상수 추출, 표현 정리)
        └── phase3  OCP 기반 전략 패턴 도입 (ItemUpdater)
            └── phase4  Conjured 아이템 추가, 총 31개 케이스
```

### 단계 요약

| Phase | 브랜치 | 내용 | 테스트 |
|---|---|---|---|
| 1 | `phase1` | 전체 테스트 작성 (안전망) | 24 passed |
| 2 | `phase2` | 상수 추출 + 표현 정리 | 24 passed |
| 3 | `phase3` | OCP 기반 전략 패턴 도입 | 24 passed |
| 4 | `phase4` | Conjured 아이템 구현 | 31 passed |
