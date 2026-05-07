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
        (5,  10, 4,  9),   # 판매기한 전, quality -1
        (0,  10, -1, 8),   # sell_in 0 -> -1, quality -2
        (-1, 10, -2, 8),   # 기한 초과, quality -2
        (5,  0,  4,  0),   # quality 0 하한 (기한 전)
        (-1, 0,  -2, 0),   # quality 0 하한 (기한 후)
        (-1, 1,  -2, 0),   # 기한 후 -2이나 0 하한으로 0
    ])
    def test_normal_item(self, sell_in, quality, expected_sell_in, expected_quality):
        item = run_update("normal", sell_in, quality)
        assert item.sell_in == expected_sell_in
        assert item.quality == expected_quality


class TestAgedBrie:
    @pytest.mark.parametrize("sell_in, quality, expected_sell_in, expected_quality", [
        (5,  10, 4,  11),  # 판매기한 전, quality +1
        (-1, 10, -2, 12),  # 기한 초과, quality +2
        (5,  49, 4,  50),  # 50 상한 도달
        (5,  50, 4,  50),  # 50 상한 유지
        (-1, 49, -2, 50),  # 기한 초과 +2이나 50 상한 도달
        (-1, 50, -2, 50),  # 기한 초과, 50 상한 유지
    ])
    def test_aged_brie(self, sell_in, quality, expected_sell_in, expected_quality):
        item = run_update("Aged Brie", sell_in, quality)
        assert item.sell_in == expected_sell_in
        assert item.quality == expected_quality


class TestBackstagePasses:
    ITEM_NAME = "Backstage passes to a TAFKAL80ETC concert"

    @pytest.mark.parametrize("sell_in, quality, expected_sell_in, expected_quality", [
        (11, 20, 10, 21),  # sell_in > 10: +1 구간
        (10, 20, 9,  22),  # sell_in <= 10: +2 구간 진입
        (6,  20, 5,  22),  # +2 구간 마지막
        (5,  20, 4,  23),  # sell_in <= 5: +3 구간 진입
        (1,  20, 0,  23),  # +3 구간 마지막
        (0,  20, -1, 0),   # 콘서트 후 quality 0
        (-1, 20, -2, 0),   # 이미 기한 초과, quality 0
        (10, 49, 9,  50),  # +2 구간, 50 상한 준수
        (11, 50, 10, 50),  # +1 구간, 50 상한 유지
        (5,  49, 4,  50),  # +3 구간, 50 상한 준수
    ])
    def test_backstage_passes(self, sell_in, quality, expected_sell_in, expected_quality):
        item = run_update(self.ITEM_NAME, sell_in, quality)
        assert item.sell_in == expected_sell_in
        assert item.quality == expected_quality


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
