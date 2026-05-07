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

- `gilded_rose.py` — 비즈니스 로직 전체. `GildedRose`와 `Item` 두 클래스만 존재.
- `tests/test_gilded_rose.py` — pytest 기반 테스트.

### 비즈니스 규칙

| 아이템 | sell_in | quality |
|---|---|---|
| 일반 아이템 | -1/일 | -1/일, 기한 초과 시 -2/일 |
| Aged Brie | -1/일 | +1/일, 기한 초과 시 +2/일 |
| Backstage passes | -1/일 | >10일: +1 / 6~10일: +2 / 1~5일: +3 / 기한 후: 0 |
| Sulfuras | 불변 | 불변 (항상 80) |

- quality 범위: 0~50 (Sulfuras 제외)
- **`Item` 클래스는 수정 불가** (외부 시스템 의존 가정)

---

## 리팩터링 계획

진행 상황과 단계별 설계는 아래 문서를 참조합니다.

- 전체 계획: [`docs/plan.md`](docs/plan.md)
- Phase별 설계 문서: [`docs/design/`](docs/design/)

### 단계 요약

| Phase | 내용 | 상태 |
|---|---|---|
| 1 | 전체 테스트 작성 (안전망) | 설계 완료 → 미구현 |
| 2 | 상수 추출 + 표현 정리 | 미시작 |
| 3 | 아이템별 메서드 분리 | 미시작 |
| 4 | 전략 패턴 도입 (ItemUpdater) | 미시작 |

### 진행 규칙

- 각 Phase 실행 전에 반드시 `docs/design/phaseN_*.md` 설계 문서를 작성하고 사용자 검토를 받습니다.
- 각 Phase 완료 후 `pytest` 전체 통과를 확인합니다.
- Phase 순서를 건너뛰지 않습니다.
