# Gilded Rose 리팩터링 계획

## 현재 코드 분석

`gilded_rose.py`의 `update_quality` 메서드는 깊게 중첩된 `if/else` 블록으로 구성되어 있으며, 아이템 종류별 로직이 하나의 메서드에 뒤섞여 있습니다.

### 비즈니스 규칙 정리

| 아이템 | sell_in 변화 | quality 변화 |
|---|---|---|
| 일반 아이템 | -1/일 | -1/일 (판매기한 초과 시 -2/일) |
| Aged Brie | -1/일 | +1/일 (판매기한 초과 시 +2/일) |
| Backstage passes | -1/일 | sell_in > 10: +1, 6~10일: +2, 1~5일: +3, 0 이하: 0으로 초기화 |
| Sulfuras | 변화 없음 | 변화 없음 (항상 80) |

- quality 최솟값: 0
- quality 최댓값: 50 (Sulfuras 제외)

---

## 단계별 리팩터링 계획

### Phase 1: 테스트 작성 (안전망 확보)

**파일**: `tests/test_gilded_rose.py`

기존 코드 동작을 정확히 기록하는 테스트를 먼저 작성합니다. 이후 모든 리팩터링 단계에서 이 테스트가 통과해야 합니다.

**작성할 테스트 케이스**:

```
일반 아이템
  - sell_in > 0: quality 1 감소, sell_in 1 감소
  - sell_in = 0: 다음날부터 quality 2 감소 (sell_in이 -1이 되는 날)
  - sell_in < 0: quality 2 감소
  - quality = 0이면 더 이상 감소하지 않음
  - quality는 음수가 되지 않음

Aged Brie
  - 매일 quality 1 증가
  - sell_in < 0이면 quality 2 증가
  - quality 50 상한 초과 불가

Backstage passes
  - sell_in > 10: quality 1 증가
  - sell_in 6~10 (포함): quality 2 증가
  - sell_in 1~5 (포함): quality 3 증가
  - sell_in <= 0 (콘서트 후): quality 0
  - quality 50 상한 초과 불가

Sulfuras
  - sell_in 변화 없음
  - quality 변화 없음

경계값
  - quality = 0인 일반 아이템
  - quality = 49인 Aged Brie (50 상한 도달)
  - quality = 50인 Aged Brie (상한 유지)
  - sell_in = 11인 Backstage passes (아직 +1 구간)
  - sell_in = 10인 Backstage passes (+2 구간 진입)
  - sell_in = 6인 Backstage passes (아직 +2 구간)
  - sell_in = 5인 Backstage passes (+3 구간 진입)
  - sell_in = 1인 Backstage passes (마지막 +3 날)
  - sell_in = 0인 Backstage passes (콘서트 당일 → quality 0)
```

---

### Phase 2: 소규모 정리 (영향 최소)

**목표**: 로직 변경 없이 가독성만 개선합니다.

1. **상수 추출** — 반복되는 문자열 리터럴을 모듈 상수로 분리
   ```python
   SULFURAS = "Sulfuras, Hand of Ragnaros"
   AGED_BRIE = "Aged Brie"
   BACKSTAGE_PASSES = "Backstage passes to a TAFKAL80ETC concert"
   ```

2. **불필요한 표현 교체**
   - `item.quality = item.quality - item.quality` → `item.quality = 0`

3. **중복 조건 제거**
   - `if item.quality < 50` 가 `if item.quality < 50` 내부에 중복되는 구조 정리

---

### Phase 3: 중간 규모 분리 (메서드 추출)

**목표**: `update_quality`의 로직을 아이템 종류별로 별도 메서드로 나눕니다.

```python
def update_quality(self):
    for item in self.items:
        self._update_item(item)

def _update_item(self, item):
    if item.name == SULFURAS:
        return
    elif item.name == AGED_BRIE:
        self._update_aged_brie(item)
    elif item.name == BACKSTAGE_PASSES:
        self._update_backstage_passes(item)
    else:
        self._update_normal_item(item)

def _update_normal_item(self, item): ...
def _update_aged_brie(self, item): ...
def _update_backstage_passes(self, item): ...
```

- quality 경계값 처리를 위한 헬퍼 추가
  ```python
  def _clamp_quality(self, item):
      item.quality = max(0, min(50, item.quality))
  ```

---

### Phase 4: 대규모 구조 변경 (전략 패턴 도입)

**목표**: 새로운 아이템 타입(예: Conjured)을 `GildedRose`를 수정하지 않고 추가할 수 있도록 합니다.

**설계**:

```
gilded_rose.py
├── Item                         (변경 없음)
├── ItemUpdater (추상 베이스)
│   ├── NormalItemUpdater
│   ├── AgedBrieUpdater
│   ├── BackstagePassUpdater
│   ├── SulfurasUpdater
│   └── ConjuredItemUpdater      (신규 아이템 추가 예시)
└── GildedRose
    └── update_quality()         (updater 디스패치만 담당)
```

**각 Updater 인터페이스**:
```python
class ItemUpdater:
    def update(self, item: Item) -> None: ...
```

**GildedRose 디스패처**:
```python
UPDATER_MAP = {
    SULFURAS: SulfurasUpdater(),
    AGED_BRIE: AgedBrieUpdater(),
    BACKSTAGE_PASSES: BackstagePassUpdater(),
}

class GildedRose:
    def update_quality(self):
        for item in self.items:
            updater = UPDATER_MAP.get(item.name, NormalItemUpdater())
            updater.update(item)
```

**장점**: Conjured 아이템 추가 시 `ConjuredItemUpdater`만 추가하고 `UPDATER_MAP`에 등록하면 됩니다.

---

## 진행 체크리스트

- [x] Phase 1: 전체 테스트 케이스 작성 및 통과 확인 (24개, branch: phase1)
- [x] Phase 2: 상수 추출 + 표현 정리 (테스트 통과 확인, branch: phase2)
- [x] Phase 3: OCP 기반 전략 패턴 도입 (테스트 통과 확인, branch: phase3)
- [x] Phase 4: Conjured 아이템 구현 및 테스트 추가 (31개, branch: phase4)

---

## 제약 사항

- `Item` 클래스는 수정하지 않습니다 (외부 시스템 의존 가정).
- 각 Phase 완료 후 반드시 전체 테스트를 실행하여 동작이 보존되는지 확인합니다.
- Phase 순서를 건너뛰지 않습니다 (안전한 점진적 변경).
