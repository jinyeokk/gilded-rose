# Phase 1 설계 문서 — 테스트 작성

## 목적

리팩터링 전에 현재 동작을 완전히 기록합니다.  
이후 모든 Phase에서 이 테스트가 통과해야 코드 동작이 보존됩니다.

---

## 테스트 파일 위치

`tests/test_gilded_rose.py` (기존 파일에 추가)

---

## 테스트 구조

pytest의 파라미터화(`@pytest.mark.parametrize`)를 활용해 케이스별 입력/기대값을 표로 관리합니다.  
각 테스트는 `update_quality()` 1회 호출 후의 `sell_in`, `quality` 값을 검증합니다.

---

## 테스트 케이스 상세

### 1. 일반 아이템 (Normal Item)

| 케이스 | 초기 sell_in | 초기 quality | 기대 sell_in | 기대 quality | 설명 |
|---|---|---|---|---|---|
| 일반 감소 | 5 | 10 | 4 | 9 | 판매기한 전, quality -1 |
| sell_in 0 → -1 | 0 | 10 | -1 | 8 | sell_in이 -1이 되는 날, quality -2 |
| 기한 초과 | -1 | 10 | -2 | 8 | sell_in < 0이면 quality -2 |
| quality 0 하한 (기한 전) | 5 | 0 | 4 | 0 | quality 0이면 감소 없음 |
| quality 0 하한 (기한 후) | -1 | 0 | -2 | 0 | 기한 초과 + quality 0 |
| quality 1 기한 후 | -1 | 1 | -2 | 0 | 기한 후 -2이지만 0 하한으로 0 |

### 2. Aged Brie

| 케이스 | 초기 sell_in | 초기 quality | 기대 sell_in | 기대 quality | 설명 |
|---|---|---|---|---|---|
| 일반 증가 | 5 | 10 | 4 | 11 | 판매기한 전, quality +1 |
| 기한 초과 증가 | -1 | 10 | -2 | 12 | sell_in < 0이면 quality +2 |
| quality 49 상한 접근 | 5 | 49 | 4 | 50 | 49 → 50 (상한 도달) |
| quality 50 상한 유지 | 5 | 50 | 4 | 50 | 50에서 증가 없음 |
| quality 49 기한 초과 | -1 | 49 | -2 | 50 | +2이지만 50 상한으로 50 |
| quality 50 기한 초과 | -1 | 50 | -2 | 50 | 50에서 증가 없음 |

### 3. Backstage passes to a TAFKAL80ETC concert

| 케이스 | 초기 sell_in | 초기 quality | 기대 sell_in | 기대 quality | 설명 |
|---|---|---|---|---|---|
| sell_in > 10 | 11 | 20 | 10 | 21 | +1 구간 |
| sell_in = 10 (+2 구간 진입) | 10 | 20 | 9 | 22 | +2 구간 |
| sell_in = 6 (+2 구간 마지막) | 6 | 20 | 5 | 22 | +2 구간 |
| sell_in = 5 (+3 구간 진입) | 5 | 20 | 4 | 23 | +3 구간 |
| sell_in = 1 (+3 구간 마지막) | 1 | 20 | 0 | 23 | +3 구간 |
| sell_in = 0 (당일 → 콘서트 후) | 0 | 20 | -1 | 0 | sell_in이 -1이 되면 quality 0 |
| sell_in 이미 음수 | -1 | 20 | -2 | 0 | quality 0 유지 |
| quality 49, +2 구간 | 10 | 49 | 9 | 50 | 50 상한 준수 |
| quality 50, +1 구간 | 11 | 50 | 10 | 50 | 50에서 증가 없음 |
| quality 49, +3 구간 | 5 | 49 | 4 | 50 | +3이지만 50 상한으로 50 |

### 4. Sulfuras, Hand of Ragnaros

| 케이스 | 초기 sell_in | 초기 quality | 기대 sell_in | 기대 quality | 설명 |
|---|---|---|---|---|---|
| 불변 | 0 | 80 | 0 | 80 | sell_in, quality 모두 변화 없음 |
| 불변 (음수 sell_in) | -1 | 80 | -1 | 80 | 변화 없음 |

---

## 테스트 코드 설계

```python
import pytest
from gilded_rose import Item, GildedRose

def run_update(name, sell_in, quality, days=1):
    item = Item(name, sell_in, quality)
    gilded_rose = GildedRose([item])
    for _ in range(days):
        gilded_rose.update_quality()
    return item


class TestNormalItem:
    @pytest.mark.parametrize("sell_in, quality, expected_sell_in, expected_quality", [
        (5,  10, 4,  9),   # 일반 감소
        (0,  10, -1, 8),   # sell_in 0 → -1, quality -2
        (-1, 10, -2, 8),   # 기한 초과
        (5,  0,  4,  0),   # quality 0 하한 (기한 전)
        (-1, 0,  -2, 0),   # quality 0 하한 (기한 후)
        (-1, 1,  -2, 0),   # 기한 후 -2이나 0 하한
    ])
    def test_normal_item(self, sell_in, quality, expected_sell_in, expected_quality):
        item = run_update("normal", sell_in, quality)
        assert item.sell_in == expected_sell_in
        assert item.quality == expected_quality


class TestAgedBrie:
    @pytest.mark.parametrize("sell_in, quality, expected_sell_in, expected_quality", [
        (5,  10, 4,  11),  # 일반 증가
        (-1, 10, -2, 12),  # 기한 초과 +2
        (5,  49, 4,  50),  # 상한 도달
        (5,  50, 4,  50),  # 상한 유지
        (-1, 49, -2, 50),  # 기한 초과 +2, 상한 도달
        (-1, 50, -2, 50),  # 기한 초과, 상한 유지
    ])
    def test_aged_brie(self, sell_in, quality, expected_sell_in, expected_quality):
        item = run_update("Aged Brie", sell_in, quality)
        assert item.sell_in == expected_sell_in
        assert item.quality == expected_quality


class TestBackstagePasses:
    ITEM_NAME = "Backstage passes to a TAFKAL80ETC concert"

    @pytest.mark.parametrize("sell_in, quality, expected_sell_in, expected_quality", [
        (11, 20, 10, 21),  # +1 구간
        (10, 20, 9,  22),  # +2 구간 진입 (sell_in <= 10)
        (6,  20, 5,  22),  # +2 구간 마지막
        (5,  20, 4,  23),  # +3 구간 진입 (sell_in <= 5)
        (1,  20, 0,  23),  # +3 구간 마지막
        (0,  20, -1, 0),   # 콘서트 후 quality 0
        (-1, 20, -2, 0),   # 이미 음수
        (10, 49, 9,  50),  # +2 상한 준수
        (11, 50, 10, 50),  # +1 상한 유지
        (5,  49, 4,  50),  # +3 상한 준수
    ])
    def test_backstage_passes(self, sell_in, quality, expected_sell_in, expected_quality):
        item = run_update(self.ITEM_NAME, sell_in, quality)
        assert item.sell_in == expected_sell_in
        assert item.quality == expected_quality


class TestSulfuras:
    ITEM_NAME = "Sulfuras, Hand of Ragnaros"

    @pytest.mark.parametrize("sell_in, quality", [
        (0,  80),
        (-1, 80),
    ])
    def test_sulfuras_never_changes(self, sell_in, quality):
        item = run_update(self.ITEM_NAME, sell_in, quality)
        assert item.sell_in == sell_in
        assert item.quality == quality
```

---

## 검증 방법

```bash
pytest tests/test_gilded_rose.py -v
```

모든 테스트가 **PASSED** 상태여야 Phase 2로 진행합니다.

---

## 주의사항

- 현재 코드 로직을 **그대로** 반영합니다. 버그가 있다면 테스트도 그 버그를 반영합니다.
- `update_quality()` 내부를 전혀 수정하지 않습니다.
- `Item` 클래스를 수정하지 않습니다.
