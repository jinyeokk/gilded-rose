# Phase 3 설계 문서 — OCP 기반 클래스 리팩터링

## 목적

새로운 아이템 타입 추가 시 **기존 코드를 수정하지 않아도 되는** 구조로 전환합니다.  
모든 변경 후 `pytest` 24개 케이스가 전부 통과해야 합니다.

---

## 문제 진단 (현재 구조)

현재 `update_quality`는 아이템 종류 판별과 각 종류의 업데이트 로직이 하나의 메서드에 섞여 있습니다.

```
GildedRose.update_quality()
├── if name == AGED_BRIE     → Aged Brie 로직
├── if name == BACKSTAGE_PASSES → Backstage 로직
├── if name == SULFURAS      → Sulfuras 로직
└── else                     → 일반 아이템 로직
```

새 아이템(예: Conjured) 추가 시 `update_quality` 내부를 직접 수정해야 합니다 → **OCP 위반**.

---

## 해결 방향 — 전략 패턴(Strategy Pattern)

각 아이템 타입의 업데이트 로직을 별도 클래스로 분리합니다.  
`GildedRose`는 어떤 updater를 쓸지 **위임**만 합니다.

새 아이템 추가 = 새 클래스 작성 + 레지스트리 등록. `GildedRose` 수정 불필요.

---

## 클래스 구조

```
gilded_rose.py
├── Item                       (수정 없음)
│
├── ItemUpdater                (추상 베이스)
│   └── update(item) → None
│
├── NormalItemUpdater(ItemUpdater)
├── AgedBrieUpdater(ItemUpdater)
├── BackstagePassUpdater(ItemUpdater)
├── SulfurasUpdater(ItemUpdater)
│
├── UPDATER_REGISTRY: dict[str, ItemUpdater]
│
└── GildedRose
    └── update_quality()       (레지스트리 조회 후 위임)
```

---

## 상세 설계

### ItemUpdater (추상 베이스)

```python
class ItemUpdater:
    def update(self, item: Item) -> None:
        raise NotImplementedError
```

Python의 `abc` 모듈 대신 단순 NotImplementedError를 사용합니다.  
인터페이스가 `update(item)` 하나뿐이므로 충분합니다.

---

### NormalItemUpdater

```python
class NormalItemUpdater(ItemUpdater):
    def update(self, item):
        item.sell_in -= 1
        item.quality -= 1
        if item.sell_in < 0:
            item.quality -= 1
        item.quality = max(0, item.quality)
```

- sell_in 감소 후 quality 감소. 기한 초과 시 추가 -1.
- `max(0, quality)`로 하한 보장.

---

### AgedBrieUpdater

```python
class AgedBrieUpdater(ItemUpdater):
    def update(self, item):
        item.sell_in -= 1
        item.quality += 1
        if item.sell_in < 0:
            item.quality += 1
        item.quality = min(50, item.quality)
```

- sell_in 감소 후 quality 증가. 기한 초과 시 추가 +1.
- `min(50, quality)`로 상한 보장.

---

### BackstagePassUpdater

```python
class BackstagePassUpdater(ItemUpdater):
    def update(self, item):
        item.sell_in -= 1
        if item.sell_in < 0:
            item.quality = 0
            return
        item.quality += 1
        if item.sell_in < 10:
            item.quality += 1
        if item.sell_in < 5:
            item.quality += 1
        item.quality = min(50, item.quality)
```

- sell_in 감소 후 기한 초과이면 즉시 quality = 0 리턴.
- sell_in < 10: +1 추가 (누적 +2)
- sell_in < 5: +1 추가 (누적 +3)
- `min(50, quality)`로 상한 보장.

> **구간 경계 검증**
> 
> | 초기 sell_in | update 후 sell_in | 적용 구간 | quality 변화 |
> |---|---|---|---|
> | 11 | 10 | sell_in >= 10: 조건 미충족 | +1 |
> | 10 | 9 | sell_in < 10: 충족 | +2 |
> | 6  | 5 | sell_in < 10 충족, < 5 미충족 | +2 |
> | 5  | 4 | sell_in < 10, < 5 모두 충족 | +3 |
> | 1  | 0 | sell_in < 10, < 5 모두 충족 | +3 |
> | 0  | -1 | 기한 초과 → quality = 0 | 0 |

---

### SulfurasUpdater

```python
class SulfurasUpdater(ItemUpdater):
    def update(self, item):
        pass  # sell_in, quality 모두 불변
```

---

### UPDATER_REGISTRY 및 GildedRose

```python
UPDATER_REGISTRY: dict[str, ItemUpdater] = {
    AGED_BRIE:        AgedBrieUpdater(),
    BACKSTAGE_PASSES: BackstagePassUpdater(),
    SULFURAS:         SulfurasUpdater(),
}

_DEFAULT_UPDATER = NormalItemUpdater()


class GildedRose(object):
    def __init__(self, items):
        self.items = items

    def update_quality(self):
        for item in self.items:
            updater = UPDATER_REGISTRY.get(item.name, _DEFAULT_UPDATER)
            updater.update(item)
```

- 등록된 이름이면 해당 updater, 없으면 `NormalItemUpdater` 사용.
- **새 아이템 추가**: `ItemUpdater` 서브클래스 작성 후 `UPDATER_REGISTRY`에 등록. `GildedRose` 미수정.

---

## OCP 준수 확인

| 시나리오 | 변경 필요 파일 |
|---|---|
| 기존 아이템 규칙 변경 (예: Aged Brie) | `AgedBrieUpdater`만 수정 |
| 신규 아이템 추가 (예: Conjured) | `ConjuredItemUpdater` 신규 작성 + registry 등록 |
| GildedRose 수정 | **불필요** |

---

## 검증 계획

### 1. unittest 통과 확인
```bash
pytest tests/test_gilded_rose.py -v
```
24개 케이스 전부 PASSED 확인.

### 2. BackstagePassUpdater 경계값 집중 확인

sell_in 구간 분기가 기존 로직과 동일하게 동작하는지  
Phase 1 테스트의 Backstage passes 10개 케이스로 검증합니다.

---

## 제약 사항

- `Item` 클래스 수정 없음.
- `UPDATER_REGISTRY`는 모듈 레벨 싱글턴으로 선언 (인스턴스 재사용).
- 기존 상수(`AGED_BRIE`, `BACKSTAGE_PASSES`, `SULFURAS`)는 그대로 유지.
