# Phase 4 설계 문서 — Conjured 아이템 구현

## 목적

Phase 3에서 도입한 OCP 구조가 실제로 동작함을 증명합니다.  
`GildedRose`와 기존 updater 클래스를 **한 줄도 수정하지 않고** 신규 아이템을 추가합니다.  
기존 24개 테스트는 그대로 통과해야 하며, Conjured 전용 테스트를 추가합니다.

---

## Conjured 아이템 비즈니스 규칙

- 일반 아이템과 동일한 구조이나 quality가 **2배 빠르게** 감소합니다.
- 판매기한 전: quality **-2**/일
- 판매기한 초과: quality **-4**/일
- quality 하한: **0** (음수 불가)
- quality 상한: 50 (일반 규칙 동일)

---

## 변경 범위

| 파일 | 변경 내용 |
|---|---|
| `gilded_rose.py` | `CONJURED` 상수, `ConjuredItemUpdater` 클래스, `UPDATER_REGISTRY` 등록 1줄 추가 |
| `tests/test_gilded_rose.py` | `TestConjured` 클래스 추가 |
| `GildedRose` | **수정 없음** |
| 기존 updater 클래스 | **수정 없음** |

---

## ConjuredItemUpdater 설계

```python
CONJURED = "Conjured Mana Cake"

class ConjuredItemUpdater(ItemUpdater):
    def update(self, item):
        item.sell_in -= 1
        item.quality -= 2
        if item.sell_in < 0:
            item.quality -= 2
        item.quality = max(0, item.quality)
```

`NormalItemUpdater`와 구조가 동일하고 감소량만 2배입니다.

---

## UPDATER_REGISTRY 등록

```python
UPDATER_REGISTRY: dict = {
    AGED_BRIE:        AgedBrieUpdater(),
    BACKSTAGE_PASSES: BackstagePassUpdater(),
    SULFURAS:         SulfurasUpdater(),
    CONJURED:         ConjuredItemUpdater(),   # 추가
}
```

---

## 추가할 테스트 케이스

### TestConjured

| 케이스 | 초기 sell_in | 초기 quality | 기대 sell_in | 기대 quality | 설명 |
|---|---|---|---|---|---|
| 판매기한 전 | 5 | 10 | 4 | 8 | quality -2 |
| sell_in 0 → -1 | 0 | 10 | -1 | 6 | 기한 초과, quality -4 |
| 기한 초과 | -1 | 10 | -2 | 6 | quality -4 |
| quality 1 기한 전 | 5 | 1 | 4 | 0 | -2이나 0 하한 |
| quality 1 기한 후 | -1 | 1 | -2 | 0 | -4이나 0 하한 |
| quality 0 | 5 | 0 | 4 | 0 | 0 유지 |
| quality 3 기한 후 | -1 | 3 | -2 | 0 | -4이나 0 하한 |

```python
class TestConjured:
    ITEM_NAME = "Conjured Mana Cake"

    @pytest.mark.parametrize("sell_in, quality, expected_sell_in, expected_quality", [
        (5,  10, 4,  8),   # 판매기한 전, quality -2
        (0,  10, -1, 6),   # sell_in 0 -> -1, quality -4
        (-1, 10, -2, 6),   # 기한 초과, quality -4
        (5,  1,  4,  0),   # -2이나 0 하한
        (-1, 1,  -2, 0),   # -4이나 0 하한
        (5,  0,  4,  0),   # quality 0 유지
        (-1, 3,  -2, 0),   # -4이나 0 하한
    ])
    def test_conjured(self, sell_in, quality, expected_sell_in, expected_quality):
        item = run_update(self.ITEM_NAME, sell_in, quality)
        assert item.sell_in == expected_sell_in
        assert item.quality == expected_quality
```

---

## 검증 계획

```bash
pytest tests/test_gilded_rose.py -v
```

- 기존 24개 케이스 PASSED 유지
- Conjured 신규 7개 케이스 PASSED
- **총 31개 통과** 확인

---

## OCP 준수 확인

| 수정 대상 | 수정 여부 |
|---|---|
| `GildedRose` | X |
| `NormalItemUpdater` | X |
| `AgedBrieUpdater` | X |
| `BackstagePassUpdater` | X |
| `SulfurasUpdater` | X |
| `UPDATER_REGISTRY` | O (등록 1줄) |
| `ConjuredItemUpdater` | O (신규 작성) |

레지스트리 등록은 확장의 일부로 허용되는 변경입니다.
