# Phase 2 설계 문서 — 가독성 정리

## 목적

로직 변경 없이 코드 가독성만 개선합니다.  
모든 변경 후 `pytest` 24개 케이스가 전부 통과해야 합니다.

---

## 변경 범위

`gilded_rose.py`만 수정합니다. `tests/`, `Item` 클래스는 건드리지 않습니다.

---

## 변경 항목

### 1. 아이템 이름 상수 추출

반복되는 문자열 리터럴을 모듈 상수로 분리합니다.

**Before**
```python
if item.name != "Aged Brie" and item.name != "Backstage passes to a TAFKAL80ETC concert":
    ...
    if item.name != "Sulfuras, Hand of Ragnaros":
```

**After**
```python
AGED_BRIE = "Aged Brie"
BACKSTAGE_PASSES = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"

if item.name != AGED_BRIE and item.name != BACKSTAGE_PASSES:
    ...
    if item.name != SULFURAS:
```

---

### 2. 무의미한 자기 참조 표현 제거

**Before**
```python
item.quality = item.quality - item.quality  # gilded_rose.py:30
```

**After**
```python
item.quality = 0
```

동작 동일, 의도 명확.

---

### 3. 중복 조건 제거

`if item.quality < 50` 블록 안에 동일 조건이 재등장하는 구조를 정리합니다.

**Before** (gilded_rose.py:12~20)
```python
if item.quality < 50:
    item.quality = item.quality + 1
    if item.name == BACKSTAGE_PASSES:
        if item.sell_in < 11:
            if item.quality < 50:        # 외부 조건과 중복
                item.quality = item.quality + 1
        if item.sell_in < 6:
            if item.quality < 50:        # 외부 조건과 중복
                item.quality = item.quality + 1
```

**After**
```python
if item.quality < 50:
    item.quality = item.quality + 1
    if item.name == BACKSTAGE_PASSES:
        if item.sell_in < 11 and item.quality < 50:
            item.quality = item.quality + 1
        if item.sell_in < 6 and item.quality < 50:
            item.quality = item.quality + 1
```

> 동작 분석: 외부 `if item.quality < 50`을 통과한 시점에서 quality는 이미 +1된 상태입니다.  
> quality가 49였다면 +1 후 50이 되어 이후 내부 `if quality < 50`은 False가 됩니다.  
> 따라서 내부 조건은 중복이 아니라 **필요한 가드**입니다 — 제거하지 않고 `and`로 병합만 합니다.

---

## 최종 결과 코드

```python
AGED_BRIE = "Aged Brie"
BACKSTAGE_PASSES = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"


class GildedRose(object):
    def __init__(self, items):
        self.items = items

    def update_quality(self):
        for item in self.items:
            if item.name != AGED_BRIE and item.name != BACKSTAGE_PASSES:
                if item.quality > 0:
                    if item.name != SULFURAS:
                        item.quality = item.quality - 1
            else:
                if item.quality < 50:
                    item.quality = item.quality + 1
                    if item.name == BACKSTAGE_PASSES:
                        if item.sell_in < 11 and item.quality < 50:
                            item.quality = item.quality + 1
                        if item.sell_in < 6 and item.quality < 50:
                            item.quality = item.quality + 1
            if item.name != SULFURAS:
                item.sell_in = item.sell_in - 1
            if item.sell_in < 0:
                if item.name != AGED_BRIE:
                    if item.name != BACKSTAGE_PASSES:
                        if item.quality > 0:
                            if item.name != SULFURAS:
                                item.quality = item.quality - 1
                    else:
                        item.quality = 0
                else:
                    if item.quality < 50:
                        item.quality = item.quality + 1


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
```

---

## 검증 계획

### 1. unittest 통과 확인
```bash
pytest tests/test_gilded_rose.py -v
```
24개 케이스 전부 PASSED 확인.

### 2. 변경 전후 동작 동일성 확인

아래 스크립트로 변경 전(`gilded_rose_original.py`)과 변경 후 결과를 비교합니다.  
모든 출력이 일치해야 합니다.

```python
# 대표 시나리오로 before/after 출력 비교
test_cases = [
    ("normal", 5, 10), ("normal", 0, 10), ("normal", -1, 0),
    ("Aged Brie", 5, 49), ("Aged Brie", -1, 50),
    ("Backstage passes to a TAFKAL80ETC concert", 11, 20),
    ("Backstage passes to a TAFKAL80ETC concert", 10, 49),
    ("Backstage passes to a TAFKAL80ETC concert", 5, 49),
    ("Backstage passes to a TAFKAL80ETC concert", 0, 20),
    ("Sulfuras, Hand of Ragnaros", 0, 80),
]
```

---

## 제약 사항

- `Item` 클래스 수정 없음.
- 중첩 구조(`if/else` 깊이)는 이번 Phase에서 그대로 유지 — 구조 개선은 Phase 3에서 수행.
- 상수는 `GildedRose` 클래스 외부 모듈 레벨에 선언.
