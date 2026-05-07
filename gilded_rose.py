AGED_BRIE = "Aged Brie"
BACKSTAGE_PASSES = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"
CONJURED = "Conjured Mana Cake"


class ItemUpdater:
    def update(self, item) -> None:
        raise NotImplementedError


class NormalItemUpdater(ItemUpdater):
    def update(self, item):
        item.sell_in -= 1
        item.quality -= 1
        if item.sell_in < 0:
            item.quality -= 1
        item.quality = max(0, item.quality)


class AgedBrieUpdater(ItemUpdater):
    def update(self, item):
        item.sell_in -= 1
        item.quality += 1
        if item.sell_in < 0:
            item.quality += 1
        item.quality = min(50, item.quality)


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


class SulfurasUpdater(ItemUpdater):
    def update(self, item):
        pass


class ConjuredItemUpdater(ItemUpdater):
    def update(self, item):
        item.sell_in -= 1
        item.quality -= 2
        if item.sell_in < 0:
            item.quality -= 2
        item.quality = max(0, item.quality)


UPDATER_REGISTRY: dict = {
    AGED_BRIE:        AgedBrieUpdater(),
    BACKSTAGE_PASSES: BackstagePassUpdater(),
    SULFURAS:         SulfurasUpdater(),
    CONJURED:         ConjuredItemUpdater(),
}

_DEFAULT_UPDATER = NormalItemUpdater()


class GildedRose(object):
    def __init__(self, items):
        self.items = items

    def update_quality(self):
        for item in self.items:
            updater = UPDATER_REGISTRY.get(item.name, _DEFAULT_UPDATER)
            updater.update(item)


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
