from dataclasses import dataclass, field
from typing import ClassVar, cast
from enum import Enum, auto

from BaseClasses import ItemClassification, Location, Region

from .Options import SekiroOptions, GoalOption
from .Items import SekiroItemCategory, item_dictionary

class MissableTypes(Enum):
    SHURA = auto()
    FULL_GAME = auto()
    ALWAYS = auto()

@dataclass
class SekiroLocationData:
    __location_id: ClassVar[int] = 1
    """The next location ID to use when creating location data."""

    name: str
    """The name of this location according to Archipelago.

    This needs to be unique within this world."""

    default_item_name: str | None
    """The name of the item that appears by default in this location.

    If this is None, that indicates that this location is an "event" that's
    automatically considered accessed as soon as it's available. Events are used
    to indicate major game transitions that aren't otherwise gated by items so
    that progression balancing and item smoothing is more accurate for Sekiro.
    """

    ap_code: int | None = None
    """Archipelago's internal ID for this location (also known as its "address")."""

    region_value: int = 0
    """The relative value of items in this location's region.

    This is used to sort locations when placing items like the base game.
    """

    static: str | None = None
    """The key in the static randomizer's Slots table that corresponds to this location.

    By default, the static randomizer chooses its location based on the region and the item name.
    If the item name is unique across the whole game, it can also look it up based on that alone. If
    there are multiple instances of the same item type in the same region, it will assume its order
    (in annotations.txt) matches Archipelago's order.

    In cases where this heuristic doesn't work, such as when Archipelago's region categorization or
    item name disagrees with the static randomizer's, this field is used to provide an explicit
    association instead.
    """

    missable: set[MissableTypes] = field(default_factory=set)
    """Whether this item is possible to permanently lose access to.

    Missable locations are always marked as excluded, so they will never contain
    progression or useful items.
    """

    npc: bool = False
    """Whether this item is contingent on following an NPC's quest."""

    prominent: bool = False
    """Whether this is one of few particularly prominent places for items to appear.

    This is a small number of locations (boss drops and progression locations)
    intended to be set as priority locations for players who don't want a lot of
    mandatory checks.

    For bosses with multiple drops, only one should be marked prominent.
    """

    progression: bool = False
    """Whether this location normally contains an item that blocks forward progress."""

    boss: bool = False
    """Whether this location is a reward for defeating a full boss."""

    miniboss: bool = False
    """Whether this location is a reward for defeating a miniboss.
    
    Minibosses are enemies with unique health bars that do not drop memories.
    """

    prosthetic: bool = False
    """Whether this location normally contains a prosthetic tool item."""

    drop: bool = False
    """Whether this is an item dropped by a (non-boss) enemy.

    This is automatically set to True if miniboss or carp is True.
    """

    shop: bool = False
    """Whether this location can appear in an NPC's shop."""

    conditional: bool = False
    """Whether this location is conditional on a progression item.

    This is used to track locations that won't become available until an unknown amount of time into
    the run, and as such shouldn't have "similar to the base game" items placed in them.
    """

    hidden: bool = False
    """Whether this location is particularly tricky to find.

    This is for players without an encyclopedic knowledge of Sekiro who don't want to get stuck looking
    for some out of the way hidden item.
    """

    headless: bool = False
    """Whether this location is dropped by a headless miniboss."""

    carp: bool = False
    """Whether this location is dropped by a Treasure Carp."""

    offering_box: bool = False
    """Whether this is an item that moves to the Offering Box after becoming unavailable.

    This is used to track items that could contain some important item that cannot be missed.
    Once the opportunity to acquire the item has passed, it will be placed in the Offering Box.    
    """

    diving: bool = False
    """Whether this location is only accessible via Mibu Breathing Technique
    
    This is used to track locations that are conditional on this progression item specifically,
    and warrant their own rule due to the amount of them.
    """

    shura: bool = False
    """Whether this location is only accessible in the Shura path
    
    This is used for locations in regions that are accessible in both goal options."""

    full_game: bool = False
    """Whether this location is only accessible in the Full Game path.
    
    This is used for locations in regions that are accessible in both goal options."""

    generic_pickup: bool = False
    """ Whether this location contains a generic loot bag item.
    
    THis is used to make a location group for generic loot bags."""

    chest: bool = False
    """ Whether this location is inside of a chest.
    
    This is used to make a location group for chests."""

    @property
    def is_event(self) -> bool:
        """Whether this location represents an event rather than a specific item pickup."""
        return self.default_item_name is None

    def is_missable(self, options: SekiroOptions):
        """Whether this location is missable given the GoalOption"""
        if MissableTypes.ALWAYS in self.missable:
            return True

        if options.goal_option == GoalOption.option_shura:
            return MissableTypes.SHURA in self.missable

        if options.goal_option == GoalOption.option_full_game:
            return MissableTypes.FULL_GAME in self.missable

        return False

    def __post_init__(self):
        if not self.is_event:
            self.ap_code = self.ap_code or SekiroLocationData.__location_id
            SekiroLocationData.__location_id += 1

    def location_groups(self) -> list[str]:
        """The names of location groups this location should appear in.

        This is computed from the properties assigned to this location."""
        names = []
        if self.prominent: names.append("Prominent")
        if self.progression: names.append("Progression")
        if self.boss: names.append("Boss Rewards")
        if self.miniboss: names.append("Miniboss Rewards")
        if self.headless: names.append("Headless")
        if self.drop: names.append("Drops")
        if self.npc: names.append("Friendly")
        if self.prosthetic: names.append("Prosthetics")
        if self.hidden: names.append("Hidden")
        if self.offering_box: names.append("Offering Box")
        if self.generic_pickup: names.append("Generic Pickups")
        if self.chest: names.append("Chests")

        default_item = item_dictionary[cast(str, self.default_item_name)]
        names.append({
                         SekiroItemCategory.ESOTERIC_TEXTS: "Esoteric Texts",
                         SekiroItemCategory.SKILLS: "Skills",
                         SekiroItemCategory.MISC: "Miscellaneous",
                         SekiroItemCategory.PRAYER_BEADS: "Prayer Beads",
                         SekiroItemCategory.UNIQUE: "Unique",
                         SekiroItemCategory.MEMORIES: "Memories",
                         SekiroItemCategory.SCALES: "Treasure Carp Scales",
                         SekiroItemCategory.UPGRADE: "Upgrade",
                         SekiroItemCategory.GOURD_SEEDS: "Gourd Seeds",
                     }[default_item.category])
        if default_item.classification == ItemClassification.progression:
            names.append("Progression")

        return names


class SekiroLocation(Location):
    game: str = "Sekiro: Shadows Die Twice"
    data: SekiroLocationData

    def __init__(
            self,
            player: int,
            data: SekiroLocationData,
            parent: Region | None = None,
            event: bool = False):
        super().__init__(player, data.name, None if event else data.ap_code, parent)
        self.data = data


# Naming conventions:
# https://gist.github.com/nex3/5bfbc00cc272c80cdb94d292f2aa87ee
location_tables: dict[str, list[SekiroLocationData]] = {
    "Tutorial": [
        # This is all flagged missable due to only being accessible again upon reaching Ashina Reservoir
        SekiroLocationData("T: Pellet - miniboss drop", "Pellet", static="01,0:51112920::", miniboss=True,
                           missable={MissableTypes.ALWAYS}),
    ],
    "Dilapidated Temple": [
        SekiroLocationData("DT: Gourd Seed - Fujioka the Info Broker", "Gourd Seed", shop=True, conditional=True),
        SekiroLocationData("DT: Sabimaru Memo - Fujioka the Info Broker", "Sabimaru Memo", shop=True, conditional=True),
        SekiroLocationData("DT: Three-story Pagoda Memo - Fujioka the Info Broker", "Three-story Pagoda Memo",
                           shop=True, conditional=True),
        SekiroLocationData("DT: Valley Apparitions Memo - Fujioka after boss killed in Guardian Ape's Burrow",
                           "Valley Apparitions Memo", shop=True, conditional=True),
        SekiroLocationData("DT: Shinobi Prosthetic - complete Tutorial", "Shinobi Prosthetic", progression=True),
        # Technically missable due to it being a pickup, not an auto drop. If you reload, it despawns.
        SekiroLocationData("DT: Hidden Tooth - complete Hanbei's quest", "Hidden Tooth", npc=True, conditional=True,
                           missable={MissableTypes.ALWAYS}),
        SekiroLocationData("DT: Pellet - next to idol", "Pellet x2", static="00,0:51100020::", generic_pickup=True),
        SekiroLocationData("DT: Light Coin Purse - behind DT", "Light Coin Purse", static="00,0:51100030::",
                           generic_pickup=True),
        SekiroLocationData("DT: Shinobi Esoteric Text - talk to Sculptor with 1 skill point", "Shinobi Esoteric Text",
                           npc=True, conditional=True),
        SekiroLocationData("DT: Prosthetic Esoteric Text - talk to Sculptor with 3 prosthetic tools",
                           "Prosthetic Esoteric Text", npc=True, conditional=True),
        # Missable in full game as second invasion removes it.
        SekiroLocationData("DT: Ashina Sake - Emma after healing Sculptor's dragonrot", "Ashina Sake",
                           missable={MissableTypes.FULL_GAME}, npc=True, conditional=True),
    ],
    "Ashina Outskirts": [
        SekiroLocationData("AO: Robert's Firecrackers - Crow's Bed & Battlefield Memorial Mob",
                           "Robert's Firecrackers", prosthetic=True, shop=True),
        SekiroLocationData("AO: Gourd Seed - Battlefield Memorial Mob", "Gourd Seed", static="00,0:-1:1100100:",
                           shop=True),
        SekiroLocationData("AO: Phantom Kunai - Anayama the Peddler", "Phantom Kunai", shop=True, offering_box=True),
        SekiroLocationData("AO: Memory: Gyoubu Oniwa", "Memory: Gyoubu Oniwa", boss=True),
        # Technically missable due to it being a pickup if not collected until second invasion. Despawns on reload.
        # (not missable in Shura)
        SekiroLocationData("AO: Young Lord's Bell Charm - Inosuke's Mother", "Young Lord's Bell Charm",
                           missable={MissableTypes.FULL_GAME}, npc=True, progression=True),
        # Assuming basic competence of not killing him in Hirata, this is not missable.
        SekiroLocationData("AO: Flame Barrel Memo - Anayama", "Flame Barrel Memo", npc=True),
        # Missable if the player does not have Flame Barrel on first encounter.
        SekiroLocationData("AO: Oil - Anayama with Flame Barrel", "Oil x2", missable={MissableTypes.ALWAYS}, npc=True,
                           conditional=True),
        SekiroLocationData("AO: Rat Description - agree to help Tengu", "Rat Description", npc=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Snap Seed - near palanquin in Underbridge Valley", "Snap Seed x5",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Pellet - left on lower path at area start", "Pellet", static="00,0:51100040::",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ungo's Sugar - broken wall above Ashina Outskirts idol", "Ungo's Sugar",
                           static="00,0:51100050::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ceramic Shard - under branch on lower path at area start", "Ceramic Shard",
                           static="00,0:51100060::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ungo's Sugar - gate house before tall grass", "Ungo's Sugar x2",
                           static="00,0:51100070::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ceramic Shard - right cliff from Outskirts idol, near broken wall", "Ceramic Shard x2",
                           static="00,0:51100080::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Fistful of Ash - cliff courtyard, broken hut", "Fistful of Ash x2",
                           static="00,0:51100090::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Pellet - left above wide gate house", "Pellet x3", static="00,0:51100100::",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AO: Ceramic Shard - destroyed house, second floor", "Ceramic Shard x3",
                           static="00,0:51100110::", generic_pickup=True),
        SekiroLocationData("AO: Mibu Balloon of Wealth - destroyed house, first floor", "Mibu Balloon of Wealth",
                           generic_pickup=True),
        SekiroLocationData("AO: Gachiin's Sugar - below cave beneath wide gate house", "Gachiin's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("AO: Light Coin Purse - room under Inosuke's Mother #1", "Light Coin Purse",
                           static="00,0:51100140::", generic_pickup=True),
        SekiroLocationData("AO: Light Coin Purse - room under Inosuke's Mother #2", "Light Coin Purse",
                           static="00,0:51100150::", generic_pickup=True),
        SekiroLocationData("AO: Light Coin Purse - room under Inosuke's Mother #3", "Light Coin Purse",
                           static="00,0:51100160::", generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Fistful of Ash - right of gate leading to Gate Path idol", "Fistful of Ash",
                           static="00,0:51100170::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AO: Pellet - up stairs, before lookout building miniboss", "Pellet",
                           static="00,0:51100180::", generic_pickup=True),
        SekiroLocationData("AO: Mibu Balloon of Wealth - left of miniboss before lookout building",
                           "Mibu Balloon of Wealth", generic_pickup=True),
        SekiroLocationData("AO: Ceramic Shard - lookout building, left room", "Ceramic Shard x2",
                           static="00,0:51100210::", generic_pickup=True),
        SekiroLocationData("AO: Gachiin's Sugar - house with headless cave shortcut", "Gachiin's Sugar x2",
                           generic_pickup=True),
        SekiroLocationData("AO: Antidote Powder - lookout building, right room", "Antidote Powder",
                           static="00,0:51100230::", generic_pickup=True),
        SekiroLocationData("AO: Divine Grass - lookout building, right room", "Divine Grass", static="00,0:51100240::",
                           generic_pickup=True),
        SekiroLocationData("AO: Pellet - just before Underbridge Valley idol", "Pellet x2", static="00,0:51100250::",
                           generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ungo's Sugar - fortress, behind house", "Ungo's Sugar", static="00,0:51100260::",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Heavy Coin Purse - fortress, courtyard house bottom floor", "Heavy Coin Purse",
                           missable={MissableTypes.FULL_GAME}, static="00,0:51100270::", generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Fistful of Ash - fortress, near dead horse", "Fistful of Ash x2",
                           static="00,0:51100280::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Pellet - fortress, near doors opened from other side", "Pellet x2",
                           static="00,0:51100290::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ako's Sugar - fortress, along left outer wall from idol", "Ako's Sugar",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Fistful of Ash - boss arena", "Fistful of Ash x2", static="00,0:51100320::",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AO: Nightjar Monocular - lookout building, grapple entrance", "Nightjar Monocular",
                           generic_pickup=True),
        SekiroLocationData("AO: Scrap Iron - courtyard after lookout building", "Scrap Iron", generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Bundled Jizo Statue - cave beneath wide gate house", "Bundled Jizo Statue",
                           hidden=True, missable={MissableTypes.FULL_GAME}, static="00,0:51100350::",
                           generic_pickup=True),
        SekiroLocationData("AO: Light Coin Purse - destroyed house, roof", "Light Coin Purse",
                           static="00,0:51100360::", generic_pickup=True),
        SekiroLocationData("AO: Pellet - behind cliffside gate", "Pellet x2", static="00,0:51100370::",
                           generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ako's Sugar - right cliff from Outskirts idol, wall cave", "Ako's Sugar", hidden=True,
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Pellet - left of gate to Gate Path idol", "Pellet", static="00,0:51100390::",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ceramic Shard - left of Gate Path idol", "Ceramic Shard x2", static="00,0:51100400::",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AO: Scrap Iron - secluded platforms, after snake skin", "Scrap Iron",
                           generic_pickup=True),
        SekiroLocationData("AO: Mibu Possession Balloon - secluded platforms, before snake skin #1",
                           "Mibu Possession Balloon", generic_pickup=True),
        SekiroLocationData("AO: Mibu Possession Balloon - secluded platforms, before snake skin #2",
                           "Mibu Possession Balloon", generic_pickup=True),
        SekiroLocationData("AO: Gachiin's Sugar - after shimmy on way to headless cave", "Gachiin's Sugar x2",
                           generic_pickup=True),
        SekiroLocationData("AO: Divine Confetti - slope before headless warning sign", "Divine Confetti",
                           generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Gachiin's Sugar - fortress, left of idol", "Gachiin's Sugar",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Ceramic Shard - fortress, courtyard outside house", "Ceramic Shard",
                           static="00,0:51100480::", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Mibu Balloon of Wealth - fortress, courtyard house bottom floor",
                           "Mibu Balloon of Wealth x3", missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AO: Ceramic Shard - before stairs next to Tengu Tower", "Ceramic Shard",
                           static="00,0:51100500::", generic_pickup=True),
        SekiroLocationData("AO: Light Coin Purse - Tengu Tower, second floor", "Light Coin Purse",
                           static="00,0:51100510::", generic_pickup=True),
        SekiroLocationData("AO: Pellet - Tengu Tower, bottom floor", "Pellet x2", static="00,0:51100520::",
                           generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Herb Catalogue Scrap - fortress, near idol, enemy drop", "Herb Catalogue Scrap",
                           drop=True, missable={MissableTypes.FULL_GAME}),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AO: Black Gunpowder - right cobblestone platform, enemy drop", "Black Gunpowder",
                           drop=True, missable={MissableTypes.FULL_GAME}),
        SekiroLocationData("AO: Ako's Spiritfall - headless cave, miniboss drop", "Ako's Spiritfall",
                           miniboss=True, headless=True),
        SekiroLocationData("AO: Shuriken Wheel - wide gate house, second floor", "Shuriken Wheel", prosthetic=True,
                           offering_box=True),
        SekiroLocationData("AO: Shinobi Medicine Rank 1 - before lookout building, miniboss drop",
                           "Shinobi Medicine Rank 1", miniboss=True),
        SekiroLocationData("AO: Gourd Seed - cliff courtyard, miniboss drop", "Gourd Seed",
                           static="00,0:6723:9025,1100500:", miniboss=True, offering_box=True),
        SekiroLocationData("AO: Gourd Seed - lookout building, left room", "Gourd Seed", static="00,0:6725::"),
        SekiroLocationData("AO: Mechanical Barrel - boss arena, boss drop", "Mechanical Barrel", prominent=True,
                           boss=True),
        SekiroLocationData("AO: Prayer Bead - cliff courtyard, miniboss drop", "Prayer Bead",
                           static="00,0:6760:9027,1100500:", miniboss=True, offering_box=True),
        SekiroLocationData("AO: Prayer Bead - before lookout building, miniboss drop", "Prayer Bead",
                           static="00,0:6761::", miniboss=True),
        SekiroLocationData("AO: Prayer Bead - courtyard after lookout building, miniboss drop", "Prayer Bead",
                           static="00,0:6762:9028,1100500:", miniboss=True, offering_box=True),
        SekiroLocationData("AO: Prayer Bead - Tengu Tower, top floor chest", "Prayer Bead", static="00,0:6788::",
                           chest=True),
        # Missable in Shura if the player refuses the quest. Otherwise, can be picked up after reaching AC/C
        SekiroLocationData("AO: Ashina Esoteric Text - Tengu after killing rats", "Ashina Esoteric Text",
                           missable={MissableTypes.SHURA}, npc=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Pellet - tree near Tengu rat quest enemy", "Pellet x2", static="02,0:51110090::",
                           missable={MissableTypes.ALWAYS}, generic_pickup=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Fistful of Ash - castle gate courtyard, corner house at tree", "Fistful of Ash x2",
                           static="02,0:51110100::", missable={MissableTypes.ALWAYS}, generic_pickup=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Ako's Sugar - castle gate courtyard, cliffside, behind wall", "Ako's Sugar x2",
                           static="02,0:51110260::", hidden=True, missable={MissableTypes.ALWAYS},
                           generic_pickup=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Light Coin Purse - building in castle gate courtyard, top floor", "Light Coin Purse",
                           static="02,0:51110270::", missable={MissableTypes.ALWAYS}, generic_pickup=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Ceramic Shard - base of stairs after Ashina Castle Gate idol", "Ceramic Shard",
                           static="02,0:51110290::", missable={MissableTypes.ALWAYS}, generic_pickup=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Scrap Iron - castle gate courtyard, hidden behind corner house", "Scrap Iron",
                           missable={MissableTypes.ALWAYS}, hidden=True, generic_pickup=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Scrap Iron - stone near Ashina Castle entrance walls", "Scrap Iron",
                           missable={MissableTypes.ALWAYS}, generic_pickup=True),
        # Generally missable after the first invasion (unless skip, but we do not assume that)
        SekiroLocationData("AO: Gachiin's Sugar - tree near Ashina Castle entrance walls", "Gachiin's Sugar x2",
                           missable={MissableTypes.ALWAYS}, generic_pickup=True),
        # Missable due to first invasion removing this enemy.
        SekiroLocationData("AO: Black Gunpowder - Tengu rat quest, enemy drop", "Black Gunpowder", drop=True,
                           missable={MissableTypes.ALWAYS}),
        SekiroLocationData("AO: Shinobi Medicine Rank 2 - Ashina Castle entrance, miniboss drop",
                           "Shinobi Medicine Rank 2", miniboss=True),
        SekiroLocationData("AO: Prayer Bead - Ashina Castle entrance, miniboss drop", "Prayer Bead",
                           static="02,0:6765::", miniboss=True),
        SekiroLocationData("ST: Black Gunpowder - room before Bell Demon's Temple idol", "Black Gunpowder",
                           static="07,0:52000480::",generic_pickup=True),
    ],
    "Hirata Estate (Young Lord's Bell Charm)": [
        SekiroLocationData("HE1: Floating Passage Text - Pot Noble Harunaga", "Floating Passage Text", shop=True,
                           conditional=True),
        SekiroLocationData("HE1: Divine Grass - Pot Noble Harunaga", "Divine Grass", shop=True),
        SekiroLocationData("HE1: Withered Red Gourd - Pot Noble Harunaga", "Withered Red Gourd", shop=True),
        SekiroLocationData("HE1: Mask Fragment: Right - Pot Noble Harunaga", "Mask Fragment: Right", shop=True,
                           conditional=True),
        SekiroLocationData("HE1: Memory: Lady Butterfly", "Memory: Lady Butterfly", boss=True, conditional=True),
        # Removed as soon as one enters Hirata 2. Not missable in Shura.
        SekiroLocationData("HE1: Hidden Temple Key - Owl", "Hidden Temple Key", npc=True, progression=True,
                           missable={MissableTypes.FULL_GAME}),
        # Removed as soon as one enters Hirata 2. Not missable in Shura.
        SekiroLocationData("HE1: Snap Seed - Audience Chamber, Inosuke", "Snap Seed", conditional=True,
                           missable={MissableTypes.FULL_GAME}),
        # Removed as soon as one enters Hirata 2. Not missable in Shura.
        SekiroLocationData("HE1: Antidote Powder - Estate Path shortcut, second right compound, NPC",
                           "Antidote Powder x2", npc=True, missable={MissableTypes.FULL_GAME}),
        # Missable for now as location may not work if the item is already given to the Great Carp. Removed for Shura.
        SekiroLocationData("HE1: Truly Precious Bait - Pot Noble Harunaga after trading 6 scales",
                           "Truly Precious Bait (Harunaga)", static="03,0:50006360::", npc=True, conditional=True,
                           missable={MissableTypes.FULL_GAME}, full_game=True),
        # Missable if Pot Noble Harunaga's bait is not fed to Great Carp. Removed for Shura.
        SekiroLocationData("HE1: Lapis Lazuli - Pot Noble Harunaga after Truly Precious Bait", "Lapis Lazuli",
                           missable={MissableTypes.FULL_GAME}, npc=True, conditional=True, full_game=True),
        SekiroLocationData("HE1: Pellet - behind start", "Pellet x2", generic_pickup=True),
        SekiroLocationData("HE1: Dousing Powder - before first bridge", "Dousing Powder x2", generic_pickup=True),
        SekiroLocationData("HE1: Mibu Possession Balloon - boat near Pot Noble Harunaga", "Mibu Possession Balloon",
                           generic_pickup=True),
        SekiroLocationData("HE1: Light Coin Purse - by Pot Noble Harunaga", "Light Coin Purse", generic_pickup=True),
        SekiroLocationData("HE1: Ungo's Sugar - left of Estate Path, over wall", "Ungo's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("HE1: Ako's Sugar - Estate Path, first compound, along right wall", "Ako's Sugar",
                           generic_pickup=True),
        SekiroLocationData("HE1: Pellet - Estate Path, first compound, largest house", "Pellet x2",
                           generic_pickup=True),
        SekiroLocationData("HE1: Ceramic Shard - bonfire houses, base of tree", "Ceramic Shard x3",
                           generic_pickup=True),
        SekiroLocationData("HE1: Fistful of Ash - Estate Path, before shortcut door", "Fistful of Ash x3",
                           static="03,0:51000110::", generic_pickup=True),
        SekiroLocationData("HE1: Fistful of Ash - tree near bonfire", "Fistful of Ash", static="03,0:51000120::",
                           generic_pickup=True),
        SekiroLocationData("HE1: Pellet - Estate Path shortcut, first left compound, well", "Pellet",
                           generic_pickup=True),
        SekiroLocationData("HE1: Light Coin Purse - Estate Path shortcut, first right compound, house",
                           "Light Coin Purse", generic_pickup=True),
        SekiroLocationData("HE1: Ungo's Sugar - Estate Path shortcut, first left compound, house", "Ungo's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("HE1: Oil - before Bamboo Thicket Slope bridge", "Oil", generic_pickup=True),
        SekiroLocationData("HE1: Mibu Possession Balloon - side path before cave, crouch opening",
                           "Mibu Possession Balloon", conditional=True, hidden=True, generic_pickup=True),
        SekiroLocationData("HE1: Dousing Powder - Bamboo Thicket Slope, grapple from first ledge",
                           "Dousing Powder x2", conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Dousing Powder - Main Hall, large building before marsh", "Dousing Powder",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Divine Confetti - Main Hall, large building before marsh", "Divine Confetti x2",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Light Coin Purse - Main Hall, left building after marsh", "Light Coin Purse",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Dousing Powder - Audience Chamber, left room", "Dousing Powder x2", conditional=True, 
                           generic_pickup=True),
        SekiroLocationData("HE1: Pellet - Audience Chamber, left room", "Pellet x2", conditional=True, 
                           generic_pickup=True),
        SekiroLocationData("HE1: Light Coin Purse - Estate Path shortcut, first left compound, roof",
                           "Light Coin Purse", generic_pickup=True),
        SekiroLocationData("HE1: Pellet - bonfire", "Pellet x2", generic_pickup=True),
        SekiroLocationData("HE1: Fistful of Ash - before first bridge, dying Nightjar", "Fistful of Ash x2",
                           static="03,0:51000260::", generic_pickup=True),
        SekiroLocationData("HE1: Ceramic Shard - Main Hall, island in the marsh", "Ceramic Shard", conditional=True, 
                           generic_pickup=True),
        SekiroLocationData("HE1: Treasure Carp Scale - behind rock before first bridge", "Treasure Carp Scale",
                           hidden=True, generic_pickup=True),
        SekiroLocationData("HE1: Ceramic Shard - Estate Path, beside idol", "Ceramic Shard x2", generic_pickup=True),
        SekiroLocationData("HE1: Mibu Balloon of Wealth - bonfire", "Mibu Balloon of Wealth", generic_pickup=True),
        SekiroLocationData("HE1: Dousing Powder - bonfire", "Dousing Powder", generic_pickup=True),
        SekiroLocationData("HE1: Gokan's Sugar - Estate Path shortcut, gate", "Gokan's Sugar", generic_pickup=True),
        SekiroLocationData("HE1: Mibu Balloon of Soul - side path before cave", "Mibu Balloon of Soul",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Bundled Jizo Statue - bamboo path behind Anayama", "Bundled Jizo Statue",
                           static="03,0:51000350::", generic_pickup=True),
        SekiroLocationData("HE1: Pellet - right of gate to Bamboo Thicket Slope idol", "Pellet x2", 
                           generic_pickup=True),
        SekiroLocationData("HE1: Mibu Possession Balloon - left of gate to Bamboo Thicket Slope idol",
                           "Mibu Possession Balloon", generic_pickup=True),
        SekiroLocationData("HE1: Fistful of Ash - after Bamboo Thicket Slope bridge", "Fistful of Ash",
                           static="03,0:51000380::", generic_pickup=True),
        SekiroLocationData("HE1: Contact Medicine - by tunnel to three-story pagoda", "Contact Medicine",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Pellet - side path before cave", "Pellet x2", conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Oil - Main Hall, between well and idol", "Oil x2", conditional=True, 
                           generic_pickup=True),
        SekiroLocationData("HE1: Oil - Audience Chamber, hallway to shinobi door", "Oil", conditional=True,
                           generic_pickup=True),
        SekiroLocationData("HE1: Divine Confetti - Audience Chamber, shinobi door", "Divine Confetti x2",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Light Coin Purse - Audience Chamber, shinobi door", "Light Coin Purse",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Mibu Balloon of Wealth - Audience Chamber, shinobi door",
                           "Mibu Balloon of Wealth", conditional=True, generic_pickup=True),
        SekiroLocationData("HE1: Mibu Balloon of Soul - Audience Chamber, room left of idol", "Mibu Balloon of Soul",
                           conditional=True, generic_pickup=True),
        # Does not drop from Juzou in Hirata 2, therefore missable if skipped here. Not missable in Shura.
        SekiroLocationData("HE1: Unrefined Sake - Main Hall, miniboss drop", "Unrefined Sake", miniboss=True,
                           missable={MissableTypes.FULL_GAME}, conditional=True),
        SekiroLocationData("HE1: Bulging Coin Purse - side path before cave, enemy drop", "Bulging Coin Purse",
                           drop=True, conditional=True),
        SekiroLocationData("HE1: Scrap Iron - three-story pagoda, enemy drop", "Scrap Iron", drop=True,
                           conditional=True),
        SekiroLocationData("HE1: Treasure Carp Scale - near first bridge, Carp drop", "Treasure Carp Scale",
                           static="03,0:52500960::", carp=True),
        SekiroLocationData("HE1: Treasure Carp Scale - near Pot Noble Harunaga, Carp drop", "Treasure Carp Scale",
                           static="03,0:52500961::", carp=True),
        SekiroLocationData("HE1: Treasure Carp Scale - under Bamboo Thicket Slope bridge, Carp drop",
                           "Treasure Carp Scale", static="03,0:52500962::", carp=True),
        SekiroLocationData("HE1: Treasure Carp Scale - underwater, under Bamboo Thicket Slope bridge, Carp drop",
                           "Treasure Carp Scale", static="03,0:52500963::", carp=True, conditional=True, diving=True),
        SekiroLocationData("HE1: Treasure Carp Scale - underwater, Dragonspring Lake, Carp drop #1",
                           "Treasure Carp Scale", static="03,0:52500964::", carp=True, conditional=True, diving=True),
        SekiroLocationData("HE1: Treasure Carp Scale - underwater, Dragonspring Lake, Carp drop #2",
                           "Treasure Carp Scale", static="03,0:52500965::", carp=True, conditional=True, diving=True),
        SekiroLocationData("HE1: Flame Barrel - bonfire", "Flame Barrel", prosthetic=True),
        SekiroLocationData("HE1: Shinobi Axe of the Monkey - Estate Path shortcut, first right compoound, shrine",
                           "Shinobi Axe of the Monkey", prosthetic=True),
        SekiroLocationData("HE1: Mist Raven's Feathers - three-story pagoda", "Mist Raven's Feathers", progression=True,
                           prosthetic=True, conditional=True),
        SekiroLocationData("HE1: Sakura Droplet - boss drop", "Sakura Droplet", prominent=True, boss=True,
                           conditional=True),
        SekiroLocationData("HE1: Prayer Bead - before Bamboo Thicket Slope, miniboss drop", "Prayer Bead",
                           static="03,0:6763::", miniboss=True),
        SekiroLocationData("HE1: Prayer Bead - Main Hall, miniboss drop", "Prayer Bead",
                           static="03,0:6764::", miniboss=True, conditional=True),
        SekiroLocationData("HE1: Prayer Bead - Audience Chamber, shinobi door chest", "Prayer Bead",
                           static="03,0:6789::", conditional=True, chest=True),
    ],
    "Ashina Castle": [
        SekiroLocationData("AC: Prayer Bead - Dungeon Memorial Mob", "Prayer Bead", static="02,0:-1:1110000:",
                           shop=True),
        SekiroLocationData("AC: Mask Fragment: Dragon - Dungeon Memorial Mob", "Mask Fragment: Dragon", shop=True),
        SekiroLocationData("AC: Anti-air Deathblow Text - Blackhat Badger", "Anti-air Deathblow Text", shop=True,
                           offering_box=True),
        SekiroLocationData("AC: Memory: Genichiro", "Memory: Genichiro", prominent=True, boss=True),
        SekiroLocationData("AC: Fragrant Flower Note - Kuro", "Fragrant Flower Note", npc=True),
        SekiroLocationData("AC: Immortal Severance Text - Kuro", "Immortal Severance Text", npc=True),
        # Missable if one does not have Rice for Kuro / does not give it to Kuro. Not in Shura.
        SekiroLocationData("AC: Sweet Rice Ball - Kuro for Rice for Kuro", "Sweet Rice Ball x2",
                           missable={MissableTypes.FULL_GAME}, npc=True, conditional=True),
        # Make this missable in Shura since we make it dependent on AC/I access in the rule.
        SekiroLocationData("AC: Page's Diary - Kuro", "Page's Diary",
                           missable={MissableTypes.SHURA}, npc=True, conditional=True),
        # This has game logic rules depending on area progression, so we make it missable.
        SekiroLocationData("AC: Okami's Ancient Text - Kuro", "Okami's Ancient Text",
                           missable={MissableTypes.SHURA}, npc=True, conditional=True),
        # Make this missable in Shura since we make it dependent on AC/I access due to unclear trigger conditions.
        SekiroLocationData("AC: Immortal Severance Scrap - Emma", "Immortal Severance Scrap",
                           missable={MissableTypes.SHURA}, npc=True, conditional=True),
        # Missable if you already have Mortal Blade when speaking to Isshin
        SekiroLocationData("AC: Unrefined Sake - Isshin", "Unrefined Sake", missable={MissableTypes.ALWAYS}, npc=True),
        SekiroLocationData("AC: Mushin Esoteric Text - Tengu after unlocking special technique", "Mushin Esoteric Text",
                           npc=True),
        # These are missable after progressing Divine Child questline to eating both Viscera (not missable in Shura)
        SekiroLocationData("AC: Ungo's Sugar - any Old Praying Woman, pop 1 balloon", "Ungo's Sugar",
                           missable={MissableTypes.FULL_GAME}, npc=True, hidden=True),
        SekiroLocationData("AC: Ako's Sugar - any Old Praying Woman, pop 2 balloons", "Ako's Sugar",
                           missable={MissableTypes.FULL_GAME}, npc=True, hidden=True),
        SekiroLocationData("AC: Divine Confetti - any Old Praying Woman, pop 3 balloons", "Divine Confetti",
                           missable={MissableTypes.FULL_GAME}, npc=True, hidden=True),
        # Only given if Fujioka's pursuers are defeated prior to beating AC boss.
        SekiroLocationData("AC: Nightjar Beacon Memo - Fujioka", "Nightjar Beacon Memo",
                           missable={MissableTypes.ALWAYS}, npc=True),
        SekiroLocationData("AC: Eel Liver - shrine across from serpent shrine", "Eel Liver x3", generic_pickup=True),
        SekiroLocationData("AC: Light Coin Purse - upper tower, shinobi door", "Light Coin Purse",
                           static="02,0:51110030::", generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AC: Light Coin Purse - house before bridge to AD", "Light Coin Purse",
                           static="02,0:51110060::",missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AC: Eel Liver - Ashina Dojo", "Eel Liver x3", generic_pickup=True),
        SekiroLocationData("AC: Mibu Possession Balloon - underwater, lake, near bridge",
                           "Mibu Possession Balloon x2", conditional=True, diving=True, static="02,0:51110080::", 
                           generic_pickup=True),
        SekiroLocationData("AC: Pellet - bird's nest before grappling to castle roof", "Pellet",
                           static="02,0:51110120::", generic_pickup=True),
        SekiroLocationData("AC: Fistful of Ash - courtyard right of Ashina Castle idol", "Fistful of Ash x3", 
                           generic_pickup=True),
        SekiroLocationData("AC: Heavy Coin Purse - wagon by Dungeon Memorial Mob", "Heavy Coin Purse",
                           static="02,0:51110110::", generic_pickup=True),
        SekiroLocationData("AC: Gachiin's Sugar - old grave, courtyard near Blackhat Badger", "Gachiin's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("AC: Pellet - upper tower, room near map room", "Pellet x2", static="02,0:51110150::", 
                           generic_pickup=True),
        SekiroLocationData("AC: Ako's Sugar - upper tower, map room", "Ako's Sugar", generic_pickup=True),
        SekiroLocationData("AC: Gokan's Sugar - upper tower, Ashina Dojo idol room", "Gokan's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("AC: Scrap Iron - lake, far ledge", "Scrap Iron x2", generic_pickup=True),
        SekiroLocationData("AC: Mibu Balloon of Spirit - serpent shrine", "Mibu Balloon of Spirit", 
                           generic_pickup=True),
        SekiroLocationData("AC: Gachiin's Sugar - old grave, bird's nest close to idol", "Gachiin's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("AC: Mibu Possession Balloon - courtyard near AR entrance", "Mibu Possession Balloon",
                           static="02,0:51110220::", generic_pickup=True),
        SekiroLocationData("AC: Scrap Magnetite - Kuro's room, behind statue", "Scrap Magnetite", 
                           generic_pickup=True),
        SekiroLocationData("AC: Eel Liver - Isshin's dojo", "Eel Liver x2", generic_pickup=True),
        SekiroLocationData("AC: Ceramic Shard - area right of main stairway, near Fujioka's pursuers", "Ceramic Shard", 
                           generic_pickup=True),
        SekiroLocationData("AC: Mibu Balloon of Wealth - main stairway, alcove near top", "Mibu Balloon of Wealth", 
                           generic_pickup=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AC: Black Gunpowder - outside building at AD entrance", "Black Gunpowder",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AC: Gokan's Sugar - basement, chest room", "Gokan's Sugar", generic_pickup=True),
        SekiroLocationData("AC: Scrap Iron - courtyard near AR entrance", "Scrap Iron", generic_pickup=True),
        SekiroLocationData("AC: Gachiin's Sugar - upper tower, rafters", "Gachiin's Sugar x2", generic_pickup=True),
        SekiroLocationData("AC: Pellet - Isshin's dojo, stairs", "Pellet x2", static="02,0:51110340::", 
                           generic_pickup=True),
        SekiroLocationData("AC: Gachiin's Sugar - bird's nest on roof near Isshin's watchtower", "Gachiin's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("AC: Scrap Iron - upper tower, map room", "Scrap Iron", generic_pickup=True),
        SekiroLocationData("AC: Light Coin Purse - upper tower exterior, birds's nest", "Light Coin Purse",
                           static="02,0:51110370::", generic_pickup=True),
        SekiroLocationData("AC: Ungo's Sugar - Blackhat Badger building, roof, bird's nest", "Ungo's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("AC: Scrap Magnetite - Ashina Dojo, side room", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("AC: Ceramic Shard - old grave, courtyard near Blackhat Badger", "Ceramic Shard", 
                           generic_pickup=True),
        SekiroLocationData("AC: Pellet - before AR gate", "Pellet", static="02,0:51110410::", generic_pickup=True),
        SekiroLocationData("AC: Ceramic Shard - bird's nest on rooftop path", "Ceramic Shard x2", 
                           generic_pickup=True),
        SekiroLocationData("AC: Heavy Coin Purse - upper tower, shinobi door", "Heavy Coin Purse",
                           static="02,0:51110440::", hidden=True, generic_pickup=True),
        SekiroLocationData("AC: Scrap Iron - ledge right of Ashina Castle idol", "Scrap Iron", generic_pickup=True),
        SekiroLocationData("AC: Treasure Carp Scale - underwater, by Ashina Castle idol", "Treasure Carp Scale",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("AC: Mibu Possession Balloon - lake, bridge", "Mibu Possession Balloon x2",
                           static="02,0:51110470::", generic_pickup=True),
        SekiroLocationData("AC: Heavy Coin Purse - underwater, lake, near headless #1", "Heavy Coin Purse", conditional=True,
                           diving=True, static="02,0:51110480::", generic_pickup=True),
        SekiroLocationData("AC: Heavy Coin Purse - underwater, lake, near headless #2", "Heavy Coin Purse", conditional=True,
                           diving=True, static="02,0:51110490::", generic_pickup=True),
        SekiroLocationData("AC: Yashariku's Sugar - underwater, lake, against castle wall",
                           "Yashariku's Sugar", conditional=True, diving=True, static="02,0:51110500::", 
                           generic_pickup=True),
        SekiroLocationData("AC: Mibu Possession Balloon - lake, under bridge", "Mibu Possession Balloon",
                           static="02,0:51110510::", generic_pickup=True),
        SekiroLocationData("AC: Dragon's Blood Droplet - old grave, near graves", "Dragon's Blood Droplet",
                           static="02,0:51110520::", generic_pickup=True),
        SekiroLocationData("AC: Light Coin Purse - old grave, courtyard near Blackhat Badger", "Light Coin Purse",
                           static="02,0:51110590::", generic_pickup=True),
        SekiroLocationData("AC: Ceramic Shard - bird's nest before Antechamber idol", "Ceramic Shard", 
                           generic_pickup=True),
        SekiroLocationData("AC: Mibu Balloon of Wealth - upper tower, stairs to Ashina Dojo idol",
                           "Mibu Balloon of Wealth", generic_pickup=True),
        SekiroLocationData("AC: Pellet - Ashina Dojo, side room", "Pellet", static="02,0:51110690::", 
                           generic_pickup=True),
        SekiroLocationData("AC: Ungo's Sugar - reservoir tower", "Ungo's Sugar x2", generic_pickup=True),
        SekiroLocationData("AC: Ceramic Shard - upper tower, right of stairs to Ashina Dojo idol", "Ceramic Shard", 
                           generic_pickup=True),
        SekiroLocationData("AC: Divine Grass - main stairway, chest at top", "Divine Grass", chest=True),
        SekiroLocationData("AC: Black Gunpowder - old grave, destroyed bridge", "Black Gunpowder", 
                           generic_pickup=True),
        # Removed once the boss at the top of AC is defeated, if Tengu was met previously.
        SekiroLocationData("AC: Isshin's Letter - Isshin's watchtower", "Isshin's Letter",
                           missable={MissableTypes.ALWAYS}, generic_pickup=True),
        SekiroLocationData("AC: Heavy Coin Purse - underwater, lake, near headless #3", "Heavy Coin Purse", conditional=True,
                           diving=True, static="02,0:51110800::", generic_pickup=True),
        SekiroLocationData("AC: Fistful of Ash - old grave, courtyard near Blackhat Badger", "Fistful of Ash", 
                           generic_pickup=True),
        SekiroLocationData("AC: Gun Fort Shrine Key - Kuro's library", "Gun Fort Shrine Key", progression=True),
        SekiroLocationData("AC: Fistful of Ash - upper tower, by Antechamber idol", "Fistful of Ash", 
                           generic_pickup=True),
        SekiroLocationData("AC: Eel Liver - basement, chest room", "Eel Liver x2", generic_pickup=True),
        SekiroLocationData("AC: Heavy Coin Purse - courtyard before Old Grave idol, enemy drop", "Heavy Coin Purse",
                           static="02,0:51110971::", drop=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AC: Scrap Magnetite - outside building at AD entrance, enemy drop", "Scrap Magnetite",
                           drop=True, missable={MissableTypes.FULL_GAME}),
        SekiroLocationData("AC: Ungo's Spiritfall - underwater, lake, headless drop", "Ungo's Spiritfall", miniboss=True,
                           conditional=True, headless=True, diving=True),
        SekiroLocationData("AC: Gatehouse Key - bridge to AD, enemy drop", "Gatehouse Key", drop=True),
        SekiroLocationData("AC: Sabimaru - basement, chest", "Sabimaru", prosthetic=True, chest=True),
        SekiroLocationData("AC: Gourd Seed - upper tower, chest near Antechamber idol", "Gourd Seed", chest=True),
        SekiroLocationData("AC: Bloodsmoke Ninjutsu - boss arena, boss drop", "Bloodsmoke Ninjutsu", boss=True),
        SekiroLocationData("AC: Prayer Bead - main stairway, miniboss drop", "Prayer Bead",
                           static="02,0:6766:9021,1100500:", miniboss=True, offering_box=True),
        SekiroLocationData("AC: Prayer Bead - Ashina Dojo, miniboss drop", "Prayer Bead",
                           static="02,0:6767:9022,1100500:", miniboss=True, offering_box=True),
        SekiroLocationData("AC: Prayer Bead - upper tower, shinobi door, chest", "Prayer Bead",
                           static="02,0:6790::", chest=True),
        SekiroLocationData("AC: Iron Fortress - Blackhat Badger", "Iron Fortress", prosthetic=True, shop=True,
                           offering_box=True),
        SekiroLocationData("AC -> SV", None),
    ],
    "Ashina Reservoir": [
        # This applies to all missables in this region:
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AR: Scrap Magnetite - starting well, miniboss drop", "Scrap Magnetite x2", miniboss=True),
        SekiroLocationData("AR: Ornamental Letter - starting well", "Ornamental Letter", generic_pickup=True),
        SekiroLocationData("AR: Scrap Iron - tree beside moon-view tower", "Scrap Iron",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AR: Scrap Iron - starting well, ledge above water", "Scrap Iron", generic_pickup=True),
        SekiroLocationData("AR: Pellet - moon-view tower, upper floor", "Pellet", missable={MissableTypes.FULL_GAME},
                           generic_pickup=True),
        SekiroLocationData("AR: Pellet - broken cart in yard", "Pellet", missable={MissableTypes.FULL_GAME}, 
                           generic_pickup=True),
        SekiroLocationData("AR: Ceramic Shard - gatehouse, below", "Ceramic Shard x2", hidden=True,
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AR: Fistful of Ash - stairs to gatehouse", "Fistful of Ash",
                           missable={MissableTypes.FULL_GAME}, generic_pickup=True),
        SekiroLocationData("AR: Scrap Iron - door left of Secret Passage", "Scrap Iron", generic_pickup=True),
        SekiroLocationData("AR: Heavy Coin Purse - gatehouse, next to chest", "Heavy Coin Purse",
                           static="01,0:51120110::", conditional=True, missable={MissableTypes.FULL_GAME}, 
                           generic_pickup=True),
        SekiroLocationData("AR: Bundled Jizo Statue - moon-view tower, red balcony", "Bundled Jizo Statue",
                           missable={MissableTypes.FULL_GAME}, hidden=True, generic_pickup=True),
        SekiroLocationData("AR: Mibu Balloon of Soul - underwater, starting well", "Mibu Balloon of Soul",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("AR: Pellet - ledge under bridge", "Pellet", generic_pickup=True),
        SekiroLocationData("AR: Fistful of Ash - ledge after miniboss", "Fistful of Ash x2", generic_pickup=True),
        SekiroLocationData("AR: Heavy Coin Purse - door left of Secret Passage", "Heavy Coin Purse",
                           static="01,0:51120160::", generic_pickup=True),
        SekiroLocationData("AR: Mibu Balloon of Spirit - moat", "Mibu Balloon of Spirit", generic_pickup=True),
        SekiroLocationData("AR: Gyoubu's Broken Horn - gatehouse, chest", "Gyoubu's Broken Horn", prosthetic=True,
                           conditional=True, offering_box=True, chest=True),
        SekiroLocationData("AR: Prayer Bead - moon-view tower, miniboss drop", "Prayer Bead",
                           static="01,0:6769:9029,1100500:", miniboss=True, offering_box=True),
        SekiroLocationData("AR: Prayer Bead - starting well, miniboss drop", "Prayer Bead", static="01,0:6770::",
                           miniboss=True),
    ],
    "Abandoned Dungeon": [
        SekiroLocationData("AD: Surgeon's Bloody Letter - start Doujun's quest", "Surgeon's Bloody Letter", npc=True),
        # The following block is missable if Doujun's quest is not progressed.
        SekiroLocationData("AD: Red Lump - Underground Waterway island, red-eyed Kotaro, enemy drop", "Red Lump",
                           npc=True, drop=True, missable={MissableTypes.ALWAYS}, conditional=True, diving=True),
        SekiroLocationData("AD: Red Lump - Underground Waterway island, red-eyed Jinzaemon, enemy drop", "Red Lump",
                           npc=True, drop=True, missable={MissableTypes.ALWAYS}, conditional=True, diving=True),
        SekiroLocationData("AD: Lump of Fat Wax - Doujun after sending subject", "Lump of Fat Wax x3",
                           missable={MissableTypes.ALWAYS}, npc=True, conditional=True),
        SekiroLocationData("AD: Surgeon's Stained Letter - Doujun requests Red Carp Eyes", "Surgeon's Stained Letter",
                           missable={MissableTypes.ALWAYS}, npc=True, conditional=True),
        SekiroLocationData("AD: Lump of Grave Wax - Doujun for Red Carp Eyes", "Lump of Grave Wax x2",
                           missable={MissableTypes.ALWAYS}, npc=True, conditional=True),
        SekiroLocationData("AD: Academics' Red Lump - Underground Waterway island, red-eyed Doujun, enemy drop",
                           "Academics' Red Lump", drop=True, npc=True, missable={MissableTypes.ALWAYS},
                           conditional=True, diving=True),

        SekiroLocationData("AD: Dosaku's Note - underwater, Doujun's cell", "Dosaku's Note", conditional=True,
                           diving=True, generic_pickup=True),
        SekiroLocationData("AD: Rotting Prisoner's Note - cell, first on the left", "Rotting Prisoner's Note", 
                           generic_pickup=True),
        SekiroLocationData("AD: Pacifying Agent - Underground Waterway island", "Pacifying Agent x2", 
                           generic_pickup=True),
        SekiroLocationData("AD: Pacifying Agent - cell, first on the right", "Pacifying Agent x2", 
                           generic_pickup=True),
        SekiroLocationData("AD: Pacifying Agent - along right wall", "Pacifying Agent x3", generic_pickup=True),
        SekiroLocationData("AD: Oil - cricket pit #1", "Oil", generic_pickup=True),
        SekiroLocationData("AD: Mibu Balloon of Soul - Bottomless Hole, wooden planks above miniboss arena",
                           "Mibu Balloon of Soul", generic_pickup=True),
        SekiroLocationData("AD: Oil - cricket pit #2", "Oil", generic_pickup=True),
        SekiroLocationData("AD: Mibu Balloon of Soul - Bottomless Hole, stalagmite in miniboss arena",
                           "Mibu Balloon of Soul x2", generic_pickup=True),
        SekiroLocationData("AD: Red Lump - corpse before Underground Waterway idol", "Red Lump", generic_pickup=True),
        SekiroLocationData("AD: Ako's Sugar - Underground Waterway island, boat", "Ako's Sugar x2", 
                           generic_pickup=True),
        SekiroLocationData("AD: Light Coin Purse - Underground Waterway island", "Light Coin Purse", 
                           generic_pickup=True),
        SekiroLocationData("AD: Bite Down - thin cave connecting AD to Bottomless Hole", "Bite Down", 
                           generic_pickup=True),
        SekiroLocationData("AD: Pacifying Agent - Bottomless Hole, small platform above miniboss arena",
                           "Pacifying Agent", generic_pickup=True),
        SekiroLocationData("AD: Bulging Coin Purse - Bottomless Hole, stalagmite near idol", "Bulging Coin Purse", 
                           generic_pickup=True),
        SekiroLocationData("AD: Light Coin Purse - underwater, Underground Waterway #1, 3-item group",
                           "Light Coin Purse", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("AD: Ceramic Shard - underwater, Underground Waterway", "Ceramic Shard", conditional=True,
                           diving=True, generic_pickup=True),
        SekiroLocationData("AD: Mibu Balloon of Soul - Bottomless Hole drop, top platform after falling",
                           "Mibu Balloon of Soul", generic_pickup=True),
        SekiroLocationData("AD: Fistful of Ash - Bottomless Hole, before drop to Ashina Depths idol",
                           "Fistful of Ash x2", generic_pickup=True),
        SekiroLocationData("AD: Mibu Balloon of Soul - underwater, grapple after path to Doujun's cell",
                           "Mibu Balloon of Soul x3", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("AD: Pacifying Agent - underwater, Doujun's cell", "Pacifying Agent x5", conditional=True,
                           diving=True, generic_pickup=True),
        SekiroLocationData("AD: Black Gunpowder - Underground Waterway island", "Black Gunpowder", 
                           generic_pickup=True),
        SekiroLocationData("AD: Scrap Magnetite - Bottomless Hole, wall in miniboss arena", "Scrap Magnetite", 
                           generic_pickup=True),
        SekiroLocationData("AD: Scrap Iron - Underground Waterway, ramp after idol", "Scrap Iron", 
                           generic_pickup=True),
        SekiroLocationData("AD: Black Gunpowder - Bottomless Hole, alcove in miniboss arena", "Black Gunpowder", 
                           generic_pickup=True),
        SekiroLocationData("AD: Light Coin Purse - underwater, Underground Waterway #2, 3-item group",
                           "Light Coin Purse", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("AD: Light Coin Purse - underwater, Underground Waterway #3, 3-item group",
                           "Light Coin Purse", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("AD: Ceremonial Tanto - Bottomless Hole, miniboss drop", "Ceremonial Tanto", miniboss=True),
        SekiroLocationData("AD -> ST", None),
        SekiroLocationData("AD -> PP", None),
    ],
    "Senpou Temple, Mt. Kongo": [
        # Missable if Kotaro's quest is not done / he is sent to Anayama or Doujun.
        SekiroLocationData("ST: Taro Persimmon - Halls of Illusion, Kotaro quest", "Taro Persimmon", npc=True,
                           missable={MissableTypes.ALWAYS}, conditional=True),
        SekiroLocationData("ST: Five-color Rice - Shugendo Memorial Mob", "Five-color Rice", shop=True),
        SekiroLocationData("ST: Memory: Screen Monkeys", "Memory: Screen Monkeys", boss=True),
        SekiroLocationData("ST: Mortal Blade - Divine Child", "Mortal Blade", npc=True, prominent=True,
                           progression=True),
        # Missable if Divine Child quest is not followed / Rice for Kuro is already obtained.
        SekiroLocationData("ST: Rice for Kuro - Divine Child for Persimmon", "Rice for Kuro", npc=True,
                           missable={MissableTypes.ALWAYS}, conditional=True),
        # Missable if Divine Child quest is not followed.
        SekiroLocationData("ST: Frozen Tears - Divine Child for both Serpent Viscera after first invasion",
                           "Frozen Tears", missable={MissableTypes.FULL_GAME}, npc=True, progression=True,
                           conditional=True, full_game=True),
        SekiroLocationData("ST: Holy Chapter: Infested - underwater, carp pond", "Holy Chapter: Infested",
                           conditional=True, diving=True),
        # Missable if Divine Child quest is not followed
        SekiroLocationData("ST: Holy Chapter: Dragon's Return - cave, blue-robed corpse after Holy Chapter: Infested",
                           "Holy Chapter: Dragon's Return", missable={MissableTypes.ALWAYS}, conditional=True),
        SekiroLocationData("ST: Monkey Booze - right room before Bell Demon's Temple idol", "Monkey Booze", 
                           generic_pickup=True),
        SekiroLocationData("ST: Red and White Pinwheel - hill with many pinwheels before bridge arena",
                           "Red and White Pinwheel", generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - after Sunken Valley Cavern idol", "Mibu Balloon of Spirit x3",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("ST: Gachiin's Sugar - broken bridge", "Gachiin's Sugar", generic_pickup=True),
        SekiroLocationData("ST: Antidote Powder - cliffside right of cricket building #1, 3-item group",
                           "Antidote Powder x2", generic_pickup=True),
        SekiroLocationData("ST: Gokan's Sugar - below Temple Grounds idol", "Gokan's Sugar", generic_pickup=True),
        SekiroLocationData("ST: Ungo's Sugar - Main Hall, right wing", "Ungo's Sugar", static="07,0:52000100::", 
                           generic_pickup=True),
        SekiroLocationData("ST: Ceramic Shard - rooftop in front of Temple Grounds idol", "Ceramic Shard x2", 
                           generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - temple grounds side path #1 ",
                           "Mibu Balloon of Spirit", generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - temple grounds side path #2",
                           "Mibu Balloon of Spirit", generic_pickup=True),
        SekiroLocationData("ST: Lump of Fat Wax - atrium, inside main building", "Lump of Fat Wax", 
                           generic_pickup=True),
        SekiroLocationData("ST: Gokan's Sugar - cricket building, left of exit window", "Gokan's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("ST: White Pinwheel - hidden cliff before Bell Demon's Temple idol", "White Pinwheel",
                           generic_pickup=True),
        SekiroLocationData("ST: Scrap Iron - uphill from Kotaro", "Scrap Iron x2", generic_pickup=True),
        SekiroLocationData("ST: Ako's Sugar - cliff left of Main Hall", "Ako's Sugar", static="07,0:52000190::", 
                           generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - area with kite mechanism", "Mibu Balloon of Spirit", 
                           generic_pickup=True),
        SekiroLocationData("ST: Ungo's Sugar - under stairs before Main Hall", "Ungo's Sugar x3",
                           static="07,0:52000210::", generic_pickup=True),
        SekiroLocationData("ST: Gokan's Sugar - cliffside temple", "Gokan's Sugar", generic_pickup=True),
        SekiroLocationData("ST: Gachiin's Sugar - left of Senpou Temple, Mt. Kongo idol building", "Gachiin's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("ST: Pellet - cave, under tree after exiting", "Pellet x2", generic_pickup=True),
        SekiroLocationData("ST: Pellet - temple grounds side path, top", "Pellet", generic_pickup=True),
        SekiroLocationData("ST: Pellet - left of broken bridge", "Pellet", generic_pickup=True),
        SekiroLocationData("ST: Heavy Coin Purse - along hidden path to Bell Demon's Temple idol", "Heavy Coin Purse",
                           static="07,0:52000280::", generic_pickup=True),
        SekiroLocationData("ST: Gachiin's Sugar - area with kite mechanism", "Gachiin's Sugar", generic_pickup=True),
        SekiroLocationData("ST: Ceramic Shard - nest before Shugendo Memorial Mob", "Ceramic Shard x3", 
                           generic_pickup=True),
        SekiroLocationData("ST: Black Gunpowder - cliffside temple #1", "Black Gunpowder x2", static="07,0:52000350::",
                           generic_pickup=True),
        SekiroLocationData("ST: Mibu Possession Balloon - left cliff before cricket building",
                           "Mibu Possession Balloon x2", generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - temple grounds side path #3",
                           "Mibu Balloon of Spirit", generic_pickup=True),
        SekiroLocationData("ST: Fistful of Ash - ground before cricket building entrance", "Fistful of Ash", 
                           generic_pickup=True),
        SekiroLocationData("ST: Light Coin Purse - cliffside right of cricket building, 3-item group",
                           "Light Coin Purse", static="07,0:52000400::", generic_pickup=True),
        SekiroLocationData("ST: Ungo's Sugar - right balcony before broken bridge", "Ungo's Sugar",
                           static="07,0:52000410::", generic_pickup=True),
        SekiroLocationData("ST: Ceramic Shard - atrium, left side outside the wall", "Ceramic Shard x2", 
                           generic_pickup=True),
        SekiroLocationData("ST: Heavy Coin Purse - temple grounds side path, broken bridge", "Heavy Coin Purse",
                           static="07,0:52000430::", generic_pickup=True),
        SekiroLocationData("ST: Ako's Sugar - stairs before cricket building", "Ako's Sugar", static="07,0:52000440::", 
                           generic_pickup=True),
        SekiroLocationData("ST: Snap Seed - after kite jump", "Snap Seed x2", conditional=True, generic_pickup=True),
        SekiroLocationData("ST: Ako's Sugar - cricket building, after grappling", "Ako's Sugar",
                           static="07,0:52000460::", generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - cricket building, right of exit", "Mibu Balloon of Spirit", 
                           generic_pickup=True),
        SekiroLocationData("ST: Antidote Powder - left corner before broken bridge", "Antidote Powder", 
                           generic_pickup=True),
        SekiroLocationData("ST: Scrap Magnetite - before Sunken Valley Cavern idol", "Scrap Magnetite",
                           conditional=True, static="07,0:52000510::", generic_pickup=True),
        SekiroLocationData("ST: Scrap Magnetite - next to Temple Grounds idol", "Scrap Magnetite",
                           static="07,0:52000520::", generic_pickup=True),
        SekiroLocationData("ST: Black Gunpowder - Main Hall, right wing", "Black Gunpowder", static="07,0:52000530::",
                           generic_pickup=True),
        SekiroLocationData("ST: Black Gunpowder - cliffside temple #2", "Black Gunpowder", static="07,0:52000540::",
                           generic_pickup=True),
        SekiroLocationData("ST: Lump of Fat Wax - Main Hall, behind large statue", "Lump of Fat Wax", 
                           generic_pickup=True),
        SekiroLocationData("ST: Ceramic Shard - cricket building, left of exit window", "Ceramic Shard x4", 
                           generic_pickup=True),
        SekiroLocationData("ST: Pellet - Main Hall, left wing", "Pellet", generic_pickup=True),
        SekiroLocationData("ST: Heavy Coin Purse - right room before Bell Demon's Temple idol", "Heavy Coin Purse",
                           static="07,0:52000590::", generic_pickup=True),
        SekiroLocationData("ST: Pellet - behind Inner Sanctum building", "Pellet x2", generic_pickup=True),
        SekiroLocationData("ST: Fistful of Ash - balcony overlooking carp pond", "Fistful of Ash x3", 
                           generic_pickup=True),
        SekiroLocationData("ST: Mibu Possession Balloon - tree above temple grounds side path",
                           "Mibu Possession Balloon", hidden=True, generic_pickup=True),
        SekiroLocationData("ST: Light Coin Purse - atrium, right side near exit", "Light Coin Purse",
                           static="07,0:52000650::", generic_pickup=True),
        SekiroLocationData("ST: Ungo's Sugar - sloped path, near enemies after bonfire", "Ungo's Sugar",
                           static="07,0:52000660::", generic_pickup=True),
        SekiroLocationData("ST: Fistful of Ash - sloped path, beside bonfire", "Fistful of Ash x5", hidden=True, 
                           generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - sloped path, base", "Mibu Balloon of Spirit",
                           generic_pickup=True),
        SekiroLocationData("ST: Gokan's Sugar - sloped path, ledge above tall grass", "Gokan's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("ST: Bundled Jizo Statue - Main Hall, amid statues left of idol", "Bundled Jizo Statue",
                           static="07,0:52000700::", generic_pickup=True),
        # Make sure to separate this from shop persimmons, so keep static
        SekiroLocationData("ST: Persimmon - temple grounds side path, persimmon tree", "Persimmon",
                           static="07,0:52000710::", generic_pickup=True),
        SekiroLocationData("ST: Dragon's Blood Droplet - Main Hall, held by statue", "Dragon's Blood Droplet",
                           static="07,0:52000720::", generic_pickup=True),
        SekiroLocationData("ST: Lump of Fat Wax - cricket building, behind shrine", "Lump of Fat Wax",
                           generic_pickup=True),
        SekiroLocationData("ST: Pacifying Agent - near left wall before cricket building", "Pacifying Agent", 
                           generic_pickup=True),
        SekiroLocationData("ST: Pellet - left of path to cricket building", "Pellet", generic_pickup=True),
        SekiroLocationData("ST: Light Coin Purse - roof of mini gate at area start", "Light Coin Purse",
                           static="07,0:52000770::", hidden=True, generic_pickup=True),
        SekiroLocationData("ST: Gachiin's Sugar - separate stone pillar in Shugendo", "Gachiin's Sugar", 
                           generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - Shugendo, cave path", "Mibu Balloon of Spirit x2", 
                           generic_pickup=True),
        SekiroLocationData("ST: Mibu Balloon of Spirit - cave, shallow section with puddle", "Mibu Balloon of Spirit", 
                           generic_pickup=True),
        SekiroLocationData("ST: Antidote Powder - cliffside right of cricket building #2, 3-item group",
                           "Antidote Powder", generic_pickup=True),
        SekiroLocationData("ST: Heavy Coin Purse - elevated cliff right of cricket building entrance",
                           "Heavy Coin Purse", static="07,0:52000840::", generic_pickup=True),
        SekiroLocationData("ST: Light Coin Purse - nest on large tree after cricket building exit", "Light Coin Purse",
                           static="07,0:52000850::", generic_pickup=True),
        SekiroLocationData("ST: Heavy Coin Purse - broken bridge, enemy drop", "Heavy Coin Purse",
                           static="07,0:52000900::", drop=True),
        SekiroLocationData("ST: Bulging Coin Purse - kill 3 enemies outside Main Hall, enemy drop",
                           "Bulging Coin Purse", drop=True, static="07,0:52000910::"),
        SekiroLocationData("ST: Scrap Magnetite - sloped path, enemies after bonfire, enemy drop", "Scrap Magnetite",
                           drop=True, static="07,0:52000930::"),
        SekiroLocationData("ST: Yellow Gunpowder - cliffside temple, miniboss drop", "Yellow Gunpowder x2",
                           miniboss=True),
        SekiroLocationData("ST: Treasure Carp Scale - carp pond, Carp drop #1", "Treasure Carp Scale",
                           static="07,0:52500970::", carp=True),
        SekiroLocationData("ST: Treasure Carp Scale - carp pond, Carp drop #2", "Treasure Carp Scale",
                           static="07,0:52500971::", carp=True),
        SekiroLocationData("ST: Senpou Esoteric Text - cave, pagoda after exiting", "Senpou Esoteric Text"),
        SekiroLocationData("ST: Breath of Nature: Shadow - bridge arena, miniboss drop", "Breath of Nature: Shadow",
                           miniboss=True),
        SekiroLocationData("ST: Gourd Seed - cricket building, main room", "Gourd Seed"),
        SekiroLocationData("ST: Puppeteer Ninjutsu - Halls of Illusion, boss drop", "Puppeteer Ninjutsu",
                           prominent=True, progression=True, boss=True),
        SekiroLocationData("ST: Prayer Bead - bridge arena, miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("ST: Prayer Bead - cliffside temple, miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("ST: Prayer Bead - underwater, carp pond, statue", "Prayer Bead", conditional=True, diving=True),
    ],
    "Sunken Valley": [
        SekiroLocationData("SV: Pellet - Gun Fort, under wooden battlement", "Pellet x2", generic_pickup=True),
        SekiroLocationData("SV: Divine Grass - pond cave, behind giant pillar", "Divine Grass", conditional=True,
                           hidden=True, diving=True, generic_pickup=True),
        SekiroLocationData("SV: Antidote Powder - Gun Fort approach, right ledge near miniboss", "Antidote Powder",
                           generic_pickup=True),
        SekiroLocationData("SV: Pacifying Agent - before pond cave, near pond", "Pacifying Agent", generic_pickup=True),
        SekiroLocationData("SV: Divine Confetti - Gun Fort chasm, dead-end tunnel", "Divine Confetti x3",
                           generic_pickup=True),
        SekiroLocationData("SV: Black Gunpowder - Gun Fort, along path to cave entrance", "Black Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("SV: Antidote Powder - shimmy before Sunken Valley idol", "Antidote Powder",
                           generic_pickup=True),
        SekiroLocationData("SV: Gokan's Sugar - Gun Fort, ledge left of cave entrance", "Gokan's Sugar", hidden=True,
                           generic_pickup=True),
        SekiroLocationData("SV: Ungo's Sugar - Gun Fort, stone pillar facing cave entrance", "Ungo's Sugar",
                           hidden=True, generic_pickup=True),
        SekiroLocationData("SV: Scrap Magnetite - Gun Fort approach, slope left of miniboss", "Scrap Magnetite",
                           generic_pickup=True),
        SekiroLocationData("SV: Scrap Magnetite - right of Sunken Valley idol", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("SV: Mibu Balloon of Soul - Gun Fort chasm, wooden planks", "Mibu Balloon of Soul x3",
                           generic_pickup=True),
        SekiroLocationData("SV: Scrap Magnetite - Gun Fort approach, rightmost ledge overlooking rope bridge",
                           "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("SV: Black Gunpowder - Gun Fort, right barricade", "Black Gunpowder x2",
                           generic_pickup=True),
        SekiroLocationData("SV: Heavy Coin Purse - Gun Fort, under wooden battlement", "Heavy Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("SV: Scrap Magnetite - Gun Fort, ledge behind barricades", "Scrap Magnetite",
                           generic_pickup=True),
        SekiroLocationData("SV: Snap Seed - Gun Fort, atop wooden battlement", "Snap Seed x3", generic_pickup=True),
        SekiroLocationData("SV: Fistful of Ash - right of Under-Shrine Valley idol", "Fistful of Ash x2",
                           generic_pickup=True),
        SekiroLocationData("SV: Scrap Magnetite - Gun Fort shrine, right of statue", "Scrap Magnetite",
                           generic_pickup=True),
        SekiroLocationData("SV: Ceramic Shard - right ledge before hidden encampment path", "Ceramic Shard",
                           generic_pickup=True),
        SekiroLocationData("SV: Yellow Gunpowder - hidden encampment", "Yellow Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("SV: Yellow Gunpowder - Gun Fort, under wooden battlement", "Yellow Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("SV: Fistful of Ash - Gun Fort approach, ground right of miniboss", "Fistful of Ash x2",
                           generic_pickup=True),
        SekiroLocationData("SV: Yellow Gunpowder - Gun Fort shrine, below in crawl space", "Yellow Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("SV: Pacifying Agent - before pond cave, behind frozen waterfall", "Pacifying Agent x3",
                           hidden=True, generic_pickup=True),
        SekiroLocationData("SV: Contact Medicine - Gun Fort chasm, bottom ledge", "Contact Medicine",
                           generic_pickup=True),
        SekiroLocationData("SV: Lump of Grave Wax - pond cave, behind miniboss", "Lump of Grave Wax", conditional=True,
                           diving=True, hidden=True, generic_pickup=True),
        SekiroLocationData("SV: Yellow Gunpowder - Gun Fort shrine, miniboss drop", "Yellow Gunpowder x2",
                           miniboss=True),
        SekiroLocationData("SV: Yellow Gunpowder - Gun Fort, enemy drop", "Yellow Gunpowder x3", drop=True),
        SekiroLocationData("SV: Gokan's Spiritfall - pond cave, miniboss drop", "Gokan's Spiritfall", conditional=True,
                           miniboss=True, headless=True, diving=True),
        SekiroLocationData("SV: Large Fan - Gun Fort shrine, statue", "Large Fan", prosthetic=True),
        SekiroLocationData("SV: Gourd Seed - behind hidden encampment", "Gourd Seed"),
        SekiroLocationData("SV: Prayer Bead - Gun Fort approach, miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("SV: Prayer Bead - Gun Fort shrine, miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("SV: Prayer Bead - before pond cave, near stone pyramid", "Prayer Bead"),
        SekiroLocationData("SV: Prayer Bead - Gun Fort chasm, bottom ledge", "Prayer Bead"),
    ],
    "Sunken Valley Passage": [
        SekiroLocationData("SVP: Green Mossy Gourd - Toxic Memorial Mob", "Green Mossy Gourd", shop=True),
        SekiroLocationData("SVP: Memory: Guardian Ape", "Memory: Guardian Ape", prominent=True, boss=True),
        SekiroLocationData("SVP: Lotus of the Palace - cave behind Guardian Ape's Watering Hole idol",
                           "Lotus of the Palace", prominent=True, progression=True),
        SekiroLocationData("SVP: Snap Seed - first left bodhi statue, base", "Snap Seed x3", generic_pickup=True),
        SekiroLocationData("SVP: Mibu Balloon of Soul - ledge under Bodhisattva Valley idol", "Mibu Balloon of Soul",
                           generic_pickup=True),
        SekiroLocationData("SVP: Scrap Magnetite - shrine cave, 3-item group", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("SVP: Snap Seed - right ledge after Gun Fort shrine", "Snap Seed x2", generic_pickup=True),
        # Missable as if you warp away before picking up, you cannot go back.
        SekiroLocationData("SVP: Dragon's Blood Droplet - Sunken Valley Cavern, after killing serpent",
                           "Dragon's Blood Droplet", missable={MissableTypes.ALWAYS}, conditional=True,
                           static="06,0:51700260::", generic_pickup=True),
        SekiroLocationData("SVP: Ungo's Sugar - left side ledge opposite of 23-enemy cluster", "Ungo's Sugar",
                           generic_pickup=True),
        SekiroLocationData("SVP: Pacifying Agent - ledge next to 23-enemy cluster", "Pacifying Agent",
                           generic_pickup=True),
        SekiroLocationData("SVP: Mibu Balloon of Soul - alcove left of swamp island", "Mibu Balloon of Soul",
                           generic_pickup=True),
        SekiroLocationData("SVP: Divine Confetti - underground shrine, ledge above", "Divine Confetti x3",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("SVP: Snap Seed - next to Toxic Memorial Mob", "Snap Seed", generic_pickup=True),
        SekiroLocationData("SVP: Light Coin Purse - swamp island, behind right mound", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("SVP: Ako's Sugar - third left bodhi statue, base", "Ako's Sugar x2", generic_pickup=True),
        SekiroLocationData("SVP: Adamantite Scrap - underwater, lake opposite from Riven Cave entrance",
                           "Adamantite Scrap", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("SVP: Scrap Magnetite - swamp island, dead tree", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("SVP: Antidote Powder - shrine cave, shortly after entering", "Antidote Powder x2",
                           generic_pickup=True),
        SekiroLocationData("SVP: Fistful of Ash - shrine cave, under low arch", "Fistful of Ash x2",
                           generic_pickup=True),
        SekiroLocationData("SVP: Fulminated Mercury - swamp island, behind left mound", "Fulminated Mercury",
                           generic_pickup=True),
        SekiroLocationData("SVP: Bulging Coin Purse - underwater, log in middle of lake", "Bulging Coin Purse",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("SVP: Yellow Gunpowder - under Bodhisattva Valley idol in toxic water", "Yellow Gunpowder",
                           static="06,0:51700580::", generic_pickup=True),
        SekiroLocationData("SVP: Heavy Coin Purse - swamp below Bodhisattva Valley idol", "Heavy Coin Purse",
                           static="06,0:51700610::", generic_pickup=True),
        SekiroLocationData("SVP: Yashariku's Sugar - underwater, lake between rocks", "Yashariku's Sugar",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("SVP: Pacifying Agent - in front of broken bodhi head", "Pacifying Agent",
                           generic_pickup=True),
        SekiroLocationData("SVP: Contact Medicine - dropdown after broken bodhi head", "Contact Medicine x3",
                           generic_pickup=True),
        SekiroLocationData("SVP: Scrap Magnetite - behind fallen bodhi statue's head", "Scrap Magnetite",
                           generic_pickup=True),
        SekiroLocationData("SVP: Contact Medicine - last upright left bodhi statue, behind", "Contact Medicine x3",
                           generic_pickup=True),
        # This is made missable in the init if the enemy rando is enabled due to it just being ridiculous
        SekiroLocationData("SVP: Monkey Booze - kill 23-enemy cluster between statues, enemy drop", "Monkey Booze",
                           drop=True),
        SekiroLocationData("SVP: Ungo's Sugar - island before Toxic Memorial Mob", "Ungo's Sugar", generic_pickup=True),
        SekiroLocationData("SVP: Scrap Magnetite - shrine cave, late along left wall and up", "Scrap Magnetite x2",
                           generic_pickup=True),
        SekiroLocationData("SVP: Mibu Balloon of Soul - underground shrine, back porch", "Mibu Balloon of Soul",
                           conditional=True, generic_pickup=True),
        SekiroLocationData("SVP: Pellet - shrine cave, 3-item group", "Pellet x2", static="06,0:51700710::",
                           generic_pickup=True),
        SekiroLocationData("SVP: Fistful of Ash - shrine cave, 3-item group", "Fistful of Ash", generic_pickup=True),
        SekiroLocationData("SVP: Dried Serpent Viscera - underground shrine, statue", "Dried Serpent Viscera",
                           progression=True, conditional=True),
        SekiroLocationData("SVP: Precious Bait - underwater, Guardian Ape's Watering Hole", "Precious Bait",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("SVP: Adamantite Scrap - grapple spot above Riven Cave idol", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("SVP: Scrap Iron - behind 23-enemy cluster", "Scrap Iron x3", generic_pickup=True),
        # Missable as if you warp away before picking up, you cannot go back.
        SekiroLocationData("SVP: Mibu Balloon of Soul - Sunken Valley Cavern, lake overlook after killing serpent",
                           "Mibu Balloon of Soul", missable={MissableTypes.ALWAYS}, conditional=True,
                           generic_pickup=True),
        # Missable as if you warp away before picking up, you cannot go back.
        SekiroLocationData("SVP: Bundled Jizo Statue - Sunken Valley Cavern, after killing serpent",
                           "Bundled Jizo Statue", missable={MissableTypes.ALWAYS}, conditional=True,
                           generic_pickup=True),
        SekiroLocationData("SVP: Treasure Carp Scale - underwater, lake at Riven Cave entrance",
                           "Treasure Carp Scale", conditional=True, diving=True, generic_pickup=True),
        # Removed for Shura.
        SekiroLocationData("SVP: Great White Whisker - Guardian Ape's Watering Hole, after killing Giant Carp",
                           "Great White Whisker", conditional=True, full_game=True),
        SekiroLocationData("SVP: Gachiin's Sugar - underwater, lake opposite from Riven Cave entrance",
                           "Gachiin's Sugar x3", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("SVP: Yellow Gunpowder - swamp island, enemy drop", "Yellow Gunpowder",
                           static="06,0:51700931::", drop=True),
        SekiroLocationData("SVP: Yellow Gunpowder - before Toxic Memorial Mob, enemy drop", "Yellow Gunpowder",
                           static="06,0:51700935::", drop=True),
        SekiroLocationData("SVP: Fresh Serpent Viscera - Sunken Valley Cavern, plunge kill serpent, enemy drop",
                           "Fresh Serpent Viscera", progression=True, drop=True, conditional=True),
        SekiroLocationData("SVP: Treasure Carp Scale - underwater, lake far from Riven Cave entrance, Carp drop",
                           "Treasure Carp Scale", static="06,0:52500968::", carp=True, conditional=True, diving=True),
        SekiroLocationData("SVP: Treasure Carp Scale - underwater, lake close to Riven Cave entrance, Carp drop",
                           "Treasure Carp Scale", static="06,0:52500969::", carp=True, conditional=True, diving=True),
        SekiroLocationData("SVP: Slender Finger - Guardian Ape's Watering Hole, boss drop", "Slender Finger",
                           boss=True, prosthetic=True),
    ],
    "Poison Pool": [
        SekiroLocationData("PP: Memory: Headless Ape", "Memory: Headless Ape", prominent=True, boss=True,
                           conditional=True),
        SekiroLocationData("PP: Pacifying Agent - next to Ashina Depths idol", "Pacifying Agent x2",
                           generic_pickup=True),
        SekiroLocationData("PP: Oil - ledge above Poison Pool idol", "Oil x3", generic_pickup=True),
        SekiroLocationData("PP: Scrap Magnetite - outcropping, among enemies", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("PP: Scrap Magnetite - central island", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("PP: Scrap Magnetite - hand of giant statue against right wall", "Scrap Magnetite",
                           generic_pickup=True),
        SekiroLocationData("PP: Yellow Gunpowder - before tallest statue top", "Yellow Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("PP: Yellow Gunpowder - behind stone head near left wall", "Yellow Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("PP: Mibu Possession Balloon - central island", "Mibu Possession Balloon x3",
                           generic_pickup=True),
        SekiroLocationData("PP: Black Gunpowder - outcropping, among enemies", "Black Gunpowder x2",
                           generic_pickup=True),
        SekiroLocationData("PP: Pellet - tiny island near Poison Pool idol", "Pellet x2", generic_pickup=True),
        SekiroLocationData("PP: Heavy Coin Purse - poison against left wall", "Heavy Coin Purse", generic_pickup=True),
        SekiroLocationData("PP: Monkey Booze - above Guardian Ape's Burrow", "Monkey Booze", generic_pickup=True),
        SekiroLocationData("PP: Malcontent's Ring - Guardian Ape's Burrow, miniboss drop", "Malcontent's Ring",
                           miniboss=True, conditional=True),
        SekiroLocationData("PP: Bestowal Ninjutsu - Guardian Ape's Burrow, boss drop", "Bestowal Ninjutsu", boss=True,
                           conditional=True),
        SekiroLocationData("PP: Prayer Bead - miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("PP: Prayer Bead - top of tallest statue", "Prayer Bead", hidden=True),
        SekiroLocationData("PP: Prayer Bead - Guardian Ape's Burrow, boss drop #1", "Prayer Bead", boss=True,
                           conditional=True),
        SekiroLocationData("PP: Prayer Bead - Guardian Ape's Burrow, boss drop #2", "Prayer Bead", boss=True,
                           conditional=True),
    ],
    "Hidden Forest": [
        SekiroLocationData("HF: Heavy Coin Purse - temple front, pit", "Heavy Coin Purse", generic_pickup=True),
        SekiroLocationData("HF: Ceramic Shard - above sinkhole, branch before bonfire", "Ceramic Shard x2",
                           generic_pickup=True),
        SekiroLocationData("HF: Mibu Balloon of Wealth - sinkhole, 3-item group", "Mibu Balloon of Wealth x3",
                           generic_pickup=True),
        SekiroLocationData("HF: Scrap Iron - sinkhole, 3-item group", "Scrap Iron x5", generic_pickup=True),
        SekiroLocationData("HF: Pellet - sinkhole, 3-item group", "Pellet", generic_pickup=True),
        SekiroLocationData("HF: Pellet - above sinkhole, ledge above Bonfire", "Pellet", generic_pickup=True),
        SekiroLocationData("HF: Light Coin Purse - above sinkhole, right side cliff", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("HF: Oil - temple front, near stone lantern", "Oil", generic_pickup=True),
        SekiroLocationData("HF: Ceramic Shard - behind temple", "Ceramic Shard x2", generic_pickup=True),
        SekiroLocationData("HF: Contact Medicine - temple front, 3-item group", "Contact Medicine x2",
                           generic_pickup=True),
        SekiroLocationData("HF: Bite Down - temple front, 3-item group", "Bite Down", generic_pickup=True),
        SekiroLocationData("HF: Light Coin Purse - temple front, 3-item group", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("HF: Yashariku's Sugar - inside temple", "Yashariku's Sugar", generic_pickup=True),
        SekiroLocationData("HF: Adamantite Scrap - ledge opposite of temple", "Adamantite Scrap", generic_pickup=True),
        SekiroLocationData("HF: Snap Seed - near shimmy in front of temple", "Snap Seed x3", generic_pickup=True),
        SekiroLocationData("HF: Fistful of Ash - cliffside, bonfire near miniboss", "Fistful of Ash",
                           generic_pickup=True),
        SekiroLocationData("HF: Pellet - cliffside, ledge hang at end", "Pellet x3", generic_pickup=True),
        SekiroLocationData("HF: Yashariku's Sugar - sinkhole, up ledge behind miniboss", "Yashariku's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("HF: Scrap Magnetite - sinkhole, beside miniboss", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("HF: Scrap Magnetite - sinkhole, gravestone on hill", "Scrap Magnetite", generic_pickup=True),
        SekiroLocationData("HF: Yellow Gunpowder - temple front, near 3-item group", "Yellow Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("HF: Lump of Fat Wax - sinkhole, beside miniboss", "Lump of Fat Wax", generic_pickup=True),
        SekiroLocationData("HF: Lump of Fat Wax - after cliffside path", "Lump of Fat Wax", generic_pickup=True),
        SekiroLocationData("HF: Mibu Balloon of Soul - above sinkhole, before second branch", "Mibu Balloon of Soul",
                           generic_pickup=True),
        SekiroLocationData("HF: Bite Down - temple front, right side", "Bite Down", generic_pickup=True),
        SekiroLocationData("HF: Oil - left of temple", "Oil", generic_pickup=True),
        SekiroLocationData("HF: Lump of Grave Wax - temple, miniboss drop", "Lump of Grave Wax", miniboss=True),
        SekiroLocationData("HF: Gachiin's Spiritfall - sinkhole, miniboss drop", "Gachiin's Spiritfall", miniboss=True,
                           headless=True),
        SekiroLocationData("HF: Unrefined Sake - cliffside, miniboss drop", "Unrefined Sake", miniboss=True),
        SekiroLocationData("HF: Prayer Bead - cliffside, miniboss drop", "Prayer Bead", miniboss=True),
    ],
    "Mibu Village": [
        SekiroLocationData("MV: Mottled Purple Gourd - Exiled Memorial Mob", "Mottled Purple Gourd", shop=True),
        SekiroLocationData("MV: Dragonspring Sake - Exiled Memorial Mob", "Dragonspring Sake",
                           static="05,0:-1:1500000:", shop=True),
        SekiroLocationData("MV: Treasure Carp Scale - Exiled Memorial Mob", "Treasure Carp Scale x2",
                           static="05,0:-1:1500000:", shop=True),
        SekiroLocationData("MV: Mibu Breathing Technique - Wedding Cave, boss drop", "Mibu Breathing Technique",
                           prominent=True, progression=True, boss=True),
        SekiroLocationData("MV: Memory: Corrupted Monk", "Memory: Corrupted Monk", boss=True),
        SekiroLocationData("MV: Dragonspring Sake - Head Priest for Water of the Palace", "Dragonspring Sake",
                           static="05,0:50006280::", npc=True, conditional=True, full_game=True),
        # Technically missable due to it being a pickup, not an auto drop. If you reload, it despawns.
        SekiroLocationData("MV: Treasure Carp Scale - Head Priest's house, enemy drop", "Treasure Carp Scale x5",
                           static = "05,0:50006281::", npc=True, drop=True, conditional=True,
                           missable={MissableTypes.ALWAYS}, full_game=True),
        # Missable if the player chooses to send Jinzaemon to Doujun or just ignores him
        SekiroLocationData("MV: Jinza's Jizo Statue - Jinzaemon reward after killing miniboss", "Jinza's Jizo Statue",
                           missable={MissableTypes.ALWAYS}, npc=True, conditional=True),
        SekiroLocationData("MV: Ashina Sake - villager fields, shrine", "Ashina Sake", generic_pickup=True),
        SekiroLocationData("MV: Shelter Stone - Wedding Cave", "Shelter Stone", prominent=True, progression=True,
                           conditional=True),
        SekiroLocationData("MV: Mibu Balloon of Soul - main path, big tree bed right", "Mibu Balloon of Soul",
                           generic_pickup=True),
        SekiroLocationData("MV: Treasure Carp Scale - near enemy downstream from Mibu Village idol",
                           "Treasure Carp Scale", static="05,0:51500230::", generic_pickup=True),
        SekiroLocationData("MV: Mibu Balloon of Soul - near tree on bank before docks", "Mibu Balloon of Soul",
                           generic_pickup=True),
        SekiroLocationData("MV: Pacifying Agent - main path, behind Shosuke's house", "Pacifying Agent",
                           generic_pickup=True),
        SekiroLocationData("MV: Mibu Balloon of Wealth - boat by the docks", "Mibu Balloon of Wealth x2",
                           generic_pickup=True),
        SekiroLocationData("MV: Fistful of Ash - second house with hole in roof", "Fistful of Ash x5",
                           generic_pickup=True),
        SekiroLocationData("MV: Pellet - dried riverbank left of big tree", "Pellet x3", static="05,0:51500280::",
                           generic_pickup=True),
        SekiroLocationData("MV: Contact Medicine - villager fields, middle", "Contact Medicine x2",
                           generic_pickup=True),
        SekiroLocationData("MV: Yellow Gunpowder - building before Water Mill idol", "Yellow Gunpowder",
                           generic_pickup=True),
        SekiroLocationData("MV: Mibu Balloon of Soul - main path, after big tree behind barricade",
                           "Mibu Balloon of Soul x2", generic_pickup=True),
        SekiroLocationData("MV: Light Coin Purse - underwater, pond village side #1", "Light Coin Purse",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("MV: Light Coin Purse - underwater, pond village side #2", "Light Coin Purse",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("MV: Precious Bait - underwater, river upstream from Head Priest's house", "Precious Bait",
                           conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("MV: Pellet - top of plank before Water Mill idol", "Pellet x2", static="05,0:51500360::",
                           generic_pickup=True),
        SekiroLocationData("MV: Contact Medicine - house before Inuhiko's house", "Contact Medicine",
                           generic_pickup=True),
        SekiroLocationData("MV: Fistful of Ash - Inuhiko's house, front", "Fistful of Ash x3", generic_pickup=True),
        SekiroLocationData("MV: Light Coin Purse - right of Exiled Memorial Mob, up ledge past enemies",
                           "Light Coin Purse", generic_pickup=True),
        SekiroLocationData("MV: Pellet - before descending to MV", "Pellet x2", static="05,0:51500400::",
                           generic_pickup=True),
        SekiroLocationData("MV: Divine Confetti - building before Water Mill idol", "Divine Confetti",
                           generic_pickup=True),
        SekiroLocationData("MV: Adamantite Scrap - Inuhiko's house, bird's nest on roof", "Adamantite Scrap",
                           static="05,0:51500450::", generic_pickup=True),
        SekiroLocationData("MV: Red Lump - Head Priest's house, behind pots", "Red Lump x2", generic_pickup=True),
        SekiroLocationData("MV: Adamantite Scrap - villager fields, upper ledge on right", "Adamantite Scrap",
                           static="05,0:51500470::", generic_pickup=True),
        SekiroLocationData("MV: Black Gunpowder - main path, before big tree", "Black Gunpowder x2",
                           generic_pickup=True),
        SekiroLocationData("MV: Lump of Fat Wax - behind house closest to Exiled Memorial Mob", "Lump of Fat Wax",
                           generic_pickup=True),
        SekiroLocationData("MV: Adamantite Scrap - Head Priest's house, behind", "Adamantite Scrap",
                           static="05,0:51500530::", generic_pickup=True),
        SekiroLocationData("MV: Lump of Fat Wax - right before bridge to Head Priest's house", "Lump of Fat Wax",
                           generic_pickup=True),
        SekiroLocationData("MV: Mibu Balloon of Soul - grapple from Inuhiko's house, up the path",
                           "Mibu Balloon of Soul x2", hidden=True, generic_pickup=True),
        SekiroLocationData("MV: Divine Confetti - Head Priest's house, statue", "Divine Confetti x5",
                           generic_pickup=True),
        SekiroLocationData("MV: Divine Grass - bottom waterfall chest", "Divine Grass", static="05,0:51500610::",
                           chest=True),
        SekiroLocationData("MV: Heavy Coin Purse - Head Priest's house, bird's nest on roof", "Heavy Coin Purse",
                           static="05,0:51500620::", generic_pickup=True),
        SekiroLocationData("MV: Light Coin Purse - hut across from Head Priest's house in bird's nest",
                           "Light Coin Purse", generic_pickup=True),
        SekiroLocationData("MV: Pellet - boat across pond", "Pellet", static="05,0:51500640::", generic_pickup=True),
        SekiroLocationData("MV: Scrap Magnetite - downstream from Mibu Village idol, enemy drop", "Scrap Magnetite",
                           drop=True),
        SekiroLocationData("MV: Treasure Carp Scale - underwater, near Water Mill idol, Carp drop",
                           "Treasure Carp Scale", static="05,0:52500967::", carp=True, conditional=True, diving=True),
        SekiroLocationData("MV: Breath of Life: Shadow - miniboss drop", "Breath of Life: Shadow", miniboss=True),
        SekiroLocationData("MV: Gourd Seed - main path, big tree bed center", "Gourd Seed"),
        SekiroLocationData("MV: Pine Resin Ember - Inuhiko's house, roof", "Pine Resin Ember", generic_pickup=True),
        SekiroLocationData("MV: Prayer Bead - miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("MV: Prayer Bead - Head Priest's house, second floor", "Prayer Bead"),
        SekiroLocationData("MV: Prayer Bead - underwater, pond chest", "Prayer Bead", conditional=True, diving=True,
                           chest=True),
        SekiroLocationData("MV: Red Carp Eyes - underwater, near the end of the pond, Carp drop", "Red Carp Eyes",
                           drop=True, conditional=True, diving=True),
    ],
    "Ashina Castle (Interior Ministry)": [
        # Removed for Shura.
        SekiroLocationData("AC/I: Aromatic Branch - boss arena, boss drop", "Aromatic Branch", prominent=True,
                           progression=True, boss=True, full_game=True),
        # Removed for Shura.
        SekiroLocationData("AC/I: Memory: Great Shinobi", "Memory: Great Shinobi", boss=True, full_game=True),
        # Removed for Full Game.
        SekiroLocationData("AC/I: Memory: Isshin Ashina", "Memory: Isshin Ashina", prominent=True, boss=True,
        shura=True),
        # Missable if one does not have Rice for Kuro / does not give it to Kuro. Removed for Shura!
        SekiroLocationData("AC/I: Sweet Rice Ball - Kuro after incense and Rice for Kuro", "Sweet Rice Ball",
                           missable={MissableTypes.FULL_GAME}, npc=True, conditional=True, full_game=True),
        # Missable if not speaking to Kuro before second invasion. Removed for Shura!
        SekiroLocationData("AC/I: Divine Grass - Kuro after entering Fountainhead Palace", "Divine Grass",
                           missable={MissableTypes.FULL_GAME}, npc=True, conditional=True, full_game=True),
        # Missable by not doing the requirements before the second invasion. Removed for Shura!
        SekiroLocationData("AC/I: Father's Bell Charm - Emma after eavesdropping on her", "Father's Bell Charm",
                           progression=True, conditional=True, missable={MissableTypes.FULL_GAME}, full_game=True),
        # Missable by not doing the requirements before the second invasion, Removed for Shura!
        SekiroLocationData("AC/I: Tomoe's Note - Emma after eavesdropping on Kuro", "Tomoe's Note", npc=True,
                           missable={MissableTypes.FULL_GAME}, full_game=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AC/I: Pellet - end of bridge from AD", "Pellet x2", missable={MissableTypes.FULL_GAME},
                           generic_pickup=True),
        SekiroLocationData("AC/I: Ceramic Shard - lake, bridge", "Ceramic Shard", generic_pickup=True),
        SekiroLocationData("AC/I: Adamantite Scrap - basement, passage to main stairway right", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("AC/I: Pellet - upper tower, rafters", "Pellet x3", generic_pickup=True),
        SekiroLocationData("AC/I: Antidote Powder - secluded courtyard", "Antidote Powder", generic_pickup=True),
        SekiroLocationData("AC/I: Adamantite Scrap - upper tower, Ashina Dojo idol room", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("AC/I: Adamantite Scrap - basement, central structure", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("AC/I: Oil - basement, passage to main stairway left", "Oil x5", generic_pickup=True),
        SekiroLocationData("AC/I: Yashariku's Sugar - moat below Ashina Castle idol", "Yashariku's Sugar",
                           generic_pickup=True),
        SekiroLocationData("AC/I: Pellet - Isshin's watchtower, balcony", "Pellet", generic_pickup=True),
        SekiroLocationData("AC/I: Black Scroll - Isshin's watchtower, chest", "Black Scroll", chest=True),
        SekiroLocationData("AC/I: Pellet - rooftop path, towards outskirts", "Pellet x2", generic_pickup=True),
        SekiroLocationData("AC/I: Scrap Magnetite - rooftop path, last roof", "Scrap Magnetite x2",
                           generic_pickup=True),
        SekiroLocationData("AC/I: Yashariku's Sugar - gate from lake to serpent shrine",
                           "Yashariku's Sugar", generic_pickup=True),
        SekiroLocationData("AC/I: Dragon's Blood Droplet - serpent shrine, corpse", "Dragon's Blood Droplet",
                           generic_pickup=True),
        SekiroLocationData("AC/I: Oil - main stairway", "Oil x2", generic_pickup=True),
        SekiroLocationData("AC/I: Oil - courtyard far right from Ashina Castle idol", "Oil x2", generic_pickup=True),
        SekiroLocationData("AC/I: Black Gunpowder - courtyard far right from Ashina Castle idol", "Black Gunpowder x3",
                           generic_pickup=True),
        SekiroLocationData("AC/I: Lump of Fat Wax - Ashina Dojo, miniboss drop", "Lump of Fat Wax x2", miniboss=True),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AC/I: Yellow Gunpowder - serpent shrine, miniboss drop", "Yellow Gunpowder x2",
                           miniboss=True, missable={MissableTypes.FULL_GAME}),
        # Removed in the second invasion, therefore not missable in Shura
        SekiroLocationData("AC/I: Heavy Coin Purse - old grave, broken bridge, enemy drop", "Heavy Coin Purse",
                           drop=True, missable={MissableTypes.FULL_GAME}, static="02,0:51110985::"),
        SekiroLocationData("AC/I: Treasure Carp Scale - underwater, by Ashina Castle idol, Carp drop",
                           "Treasure Carp Scale", static="02,0:52500966::", carp=True, conditional=True, diving=True),
        SekiroLocationData("AC/I: One Mind - boss arena, boss drop", "One Mind", boss=True, shura=True),
        SekiroLocationData("AC/I: Shinobi Medicine Rank 3 - basement, miniboss drop", "Shinobi Medicine Rank 3",
                           miniboss=True),
        SekiroLocationData("AC/I: Prayer Bead - basement, miniboss drop", "Prayer Bead", static="02,0:6778::",
                           miniboss=True),
        SekiroLocationData("AC/I: Prayer Bead - Ashina Dojo, miniboss drop", "Prayer Bead", static="02,0:6779::",
                           miniboss=True),
        SekiroLocationData("AC/I: Prayer Bead - serpent shrine, miniboss drop", "Prayer Bead",
                           static="02,0:6780:9035,1100500:", miniboss=True, offering_box=True),
    ],
    "Hirata Estate (Father's Bell Charm)": [
        SekiroLocationData("HE2: Aromatic Flower - boss drop", "Aromatic Flower", prominent=True, boss=True),
        SekiroLocationData("HE2: Memory: Foster Father", "Memory: Foster Father", boss=True),
        SekiroLocationData("HE2: Fulminated Mercury - burning courtyard, after miniboss", "Fulminated Mercury",
                           generic_pickup=True),
        SekiroLocationData("HE2: Adamantite Scrap - Main Hall, roof near three enemies", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("HE2: Adamantite Scrap - Main Hall, tree at entrance to Audience Chamber",
                           "Adamantite Scrap", generic_pickup=True),
        SekiroLocationData("HE2: Fulminated Mercury - Audience Chamber, hallway to shinobi door", "Fulminated Mercury",
                           generic_pickup=True),
        SekiroLocationData("HE2: Mibu Balloon of Wealth - Main Hall, open area before marsh",
                           "Mibu Balloon of Wealth x2", generic_pickup=True),
        SekiroLocationData("HE2: Fistful of Ash - Main Hall, corpse of Ashina Elite near miniboss", "Fistful of Ash",
                           generic_pickup=True),
        SekiroLocationData("HE2: Light Coin Purse - Main Hall, left building after marsh", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("HE2: Ashina Sake - Main Hall, left building after marsh", "Ashina Sake",
                           generic_pickup=True),
        SekiroLocationData("HE2: Pellet - Audience Chamber, room straight from entrance", "Pellet x3",
                           generic_pickup=True),
        SekiroLocationData("HE2: Gokan's Sugar - Audience Chamber, left second room", "Gokan's Sugar x2",
                           generic_pickup=True),
        SekiroLocationData("HE2: Adamantite Scrap - burning courtyard, miniboss drop", "Adamantite Scrap x2",
                           miniboss=True),
        SekiroLocationData("HE2: Prayer Bead - burning courtyard, miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("HE2: Prayer Bead - Main Hall, miniboss drop", "Prayer Bead", miniboss=True),
    ],
    "Fountainhead Palace (before underwater progression)": [
        SekiroLocationData("FP1: Mask Fragment: Left - Pot Noble Koremori", "Mask Fragment: Left", shop=True),
        SekiroLocationData("FP1: Dragon's Blood Droplet - Pot Noble Koremori", "Dragon's Blood Droplet", shop=True),
        SekiroLocationData("FP1: Memory: True Monk", "Memory: True Monk", boss=True),
        # Missable as location may not work if the item is already given to the Great Carp
        SekiroLocationData("FP1: Truly Precious Bait - Pot Noble Koremori after 9 scales",
                           "Truly Precious Bait (Koremori)", npc=True, missable={MissableTypes.FULL_GAME}),
        SekiroLocationData("FP1: Mibu Balloon of Soul - first building after descent from Vermilion Bridge",
                           "Mibu Balloon of Soul", generic_pickup=True),
        SekiroLocationData("FP1: Light Coin Purse - log left of first building", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP1: Mibu Balloon of Wealth - second building backside, room under overhang",
                           "Mibu Balloon of Wealth", generic_pickup=True),
        SekiroLocationData("FP1: Eel Liver - courtyard, behind bridge", "Eel Liver x2", generic_pickup=True),
        SekiroLocationData("FP1: Ungo's Sugar - courtyard, middle between trees", "Ungo's Sugar", generic_pickup=True),
        SekiroLocationData("FP1: Heavy Coin Purse - courtyard, middle between trees", "Heavy Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP1: Yashariku's Sugar - courtyard, tree left of door to idol", "Yashariku's Sugar x2",
                           generic_pickup=True),
        SekiroLocationData("FP1: Treasure Carp Scale - Mibu Manor, dive in left corner before exit #1",
                           "Treasure Carp Scale", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("FP1: Bite Down - Mibu Manor, room with old woman", "Bite Down x2", generic_pickup=True),
        SekiroLocationData("FP1: Treasure Carp Scale - Mibu Manor, dive in left corner before exit #2",
                           "Treasure Carp Scale", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("FP1: Pellet - Mibu Manor, central open area under tree", "Pellet", generic_pickup=True),
        SekiroLocationData("FP1: Ako's Sugar - Mibu Manor, tree outside window at first enemy", "Ako's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("FP1: Eel Liver - Mibu Manor, first house on left", "Eel Liver x3", generic_pickup=True),
        SekiroLocationData("FP1: Divine Confetti - Mibu Manor, far left corner", "Divine Confetti x2",
                           generic_pickup=True),
        SekiroLocationData("FP1: Yellow Gunpowder - Mibu Manor, first left house dead end", "Yellow Gunpowder x4",
                           generic_pickup=True),
        SekiroLocationData("FP1: Adamantite Scrap - Mibu Manor, room with chest", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("FP1: Divine Grass - Mibu Manor, chest in room across water", "Divine Grass", chest=True),
        SekiroLocationData("FP1: Divine Confetti - behind pagoda at Flower Viewing Stage idol", "Divine Confetti x3",
                           generic_pickup=True),
        SekiroLocationData("FP1: Adamantite Scrap - beside Mibu Manor, 3-item group", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("FP1: Yashariku's Sugar - beside Mibu Manor, 3-item group", "Yashariku's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("FP1: Bulging Coin Purse - beside Mibu Manor, 3-item group", "Bulging Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP1: Pellet - beside Mibu Manor, along wall", "Pellet x2", generic_pickup=True),
        SekiroLocationData("FP1: Mibu Balloon of Soul - past bridge, building across from bridge",
                           "Mibu Balloon of Soul", generic_pickup=True),
        SekiroLocationData("FP1: Mibu Balloon of Soul - past bridge, underneath first platform",
                           "Mibu Balloon of Soul", generic_pickup=True),
        SekiroLocationData("FP1: Ceramic Shard - past bridge, below platforms at water intersection",
                           "Ceramic Shard x3", generic_pickup=True),
        SekiroLocationData("FP1: Adamantite Scrap - roof of submerged building near Mibu Manor", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("FP1: Light Coin Purse - past bridge, giant tree base, front", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP1: Heavy Coin Purse - past bridge, giant tree base, left", "Heavy Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP1: Bundled Jizo Statue - behind waterfall miniboss", "Bundled Jizo Statue",
                           generic_pickup=True),
        SekiroLocationData("FP1: Eel Liver - past bridge, end of small stream left", "Eel Liver x2",
                           generic_pickup=True),
        SekiroLocationData("FP1: Mibu Possession Balloon - by three enemies near waterfall miniboss #1",
                           "Mibu Possession Balloon", generic_pickup=True),
        SekiroLocationData("FP1: Mibu Possession Balloon - by three enemies near waterfall miniboss #2",
                           "Mibu Possession Balloon", generic_pickup=True),
        SekiroLocationData("FP1: Pellet - past bridge, left before stairs to Palace Grounds", "Pellet x2",
                           generic_pickup=True),
        SekiroLocationData("FP1: Gokan's Sugar - past bridge, left-most high roof", "Gokan's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("FP1: Divine Confetti - near Pot Noble Koremori", "Divine Confetti x2", generic_pickup=True),
        SekiroLocationData("FP1: Bulging Coin Purse - lower branch near Great Sakura miniboss", "Bulging Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP1: Treasure Carp Scale - Mibu Manor, dive in left corner before exit #3",
                           "Treasure Carp Scale", conditional=True, diving=True, generic_pickup=True),
        SekiroLocationData("FP1: Adamantite Scrap - courtyard, inside left building", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("FP1: Adamantite Scrap - inside building in middle of lake", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("FP1: Pellet - Vermilion Bridge, behind collapsed strawman", "Pellet x2",
                           generic_pickup=True),
        SekiroLocationData("FP1: Lump of Grave Wax - first bridge into water", "Lump of Grave Wax",
                           generic_pickup=True),
        SekiroLocationData("FP1: Lump of Grave Wax - Mibu Manor, booth in house with rafters", "Lump of Grave Wax",
                           generic_pickup=True),
        SekiroLocationData("FP1: Lump of Grave Wax - nearly submerged house roof in lake", "Lump of Grave Wax",
                           generic_pickup=True),
        SekiroLocationData("FP1: Water of the Palace - Mibu Manor, dive in left corner before exit, chest",
                           "Water of the Palace", conditional=True, diving=True, chest=True),
        SekiroLocationData("FP1: Ceramic Shard - bird's nest on wall before courtyard", "Ceramic Shard x3",
                           generic_pickup=True),
        SekiroLocationData("FP1: Lapis Lazuli - past bridge, at waterfall, miniboss drop", "Lapis Lazuli",
                           miniboss=True, static="08,0:52500930::"),
        SekiroLocationData("FP1: Dragonspring Sake - before Great Sakura idol, enemy drop", "Dragonspring Sake",
                           drop=True),
        SekiroLocationData("FP1: A Beast's Karma - beside Mibu Manor, miniboss drop", "A Beast's Karma", miniboss=True),
        SekiroLocationData("FP1: Dragon's Tally Board - Vermilion Bridge, boss drop", "Dragon's Tally Board",
                           prominent=True, boss=True),
        SekiroLocationData("FP1: Prayer Bead - beside Mibu Manor, miniboss drop", "Prayer Bead", miniboss=True),
        SekiroLocationData("FP1: Prayer Bead - Great Sakura, miniboss drop", "Prayer Bead", miniboss=True),
    ],
    "Fountainhead Palace (underwater progression)": [
        SekiroLocationData("FP2: Divine Dragon's Tears - Sanctuary, boss drop", "Divine Dragon's Tears",
                           prominent=True, progression=True, boss=True),
        SekiroLocationData("FP2: Memory: Divine Dragon", "Memory: Divine Dragon", boss=True),
        SekiroLocationData("FP2: Treasure Carp Scale - Feeding Grounds, feed Great Carp once", "Treasure Carp Scale",
                           npc=True, conditional=True),
        SekiroLocationData("FP2: Treasure Carp Scale - Feeding Grounds, feed Great Carp twice",
                           "Treasure Carp Scale x3", npc=True, conditional=True, missable={MissableTypes.FULL_GAME}),
        # Missable if one does not complete the Great Carp feeding quest
        SekiroLocationData("FP2: Divine Grass - Feeding Grounds, Attendant for Great White Whisker", "Divine Grass",
                           npc=True, conditional=True),
        # Missable if Pot Noble Harunaga's bait is not fed to Great Carp
        SekiroLocationData("FP2: Lapis Lazuli - Koremori's pot after Truly Precious Bait", "Lapis Lazuli",
                           missable={MissableTypes.FULL_GAME}, npc=True, conditional=True),
        SekiroLocationData("FP2: Light Coin Purse - underwater, near Pot Noble Koremori", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP2: Scrap Magnetite - underwater, near Pot Noble Koremori", "Scrap Magnetite x3",
                           generic_pickup=True),
        SekiroLocationData("FP2: Red Lump - underwater, right of demolished bridge", "Red Lump", generic_pickup=True),
        SekiroLocationData("FP2: Precious Bait - underwater, below Feeding Grounds", "Precious Bait",
                           generic_pickup=True),
        SekiroLocationData("FP2: Ceramic Shard - underwater, entrance to Great Carp ravine", "Ceramic Shard x2",
                           generic_pickup=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, inside house along right wall #1",
                           "Treasure Carp Scale", generic_pickup=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, inside house along right wall #2",
                           "Treasure Carp Scale", generic_pickup=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, inside house along right wall #3",
                           "Treasure Carp Scale", generic_pickup=True),
        SekiroLocationData("FP2: Precious Bait - underwater, building beneath Great Sakura miniboss", "Precious Bait",
                           generic_pickup=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, giant skeleton near headless #1",
                           "Treasure Carp Scale", generic_pickup=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, giant skeleton near headless #2",
                           "Treasure Carp Scale", generic_pickup=True),
        SekiroLocationData("FP2: Precious Bait - underwater, log near headless", "Precious Bait", generic_pickup=True),
        SekiroLocationData("FP2: Light Coin Purse - underwater, near bottom of Great Carp ravine", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP2: Adamantite Scrap - underwater, further bottom of Great Carp ravine",
                           "Adamantite Scrap", generic_pickup=True),
        SekiroLocationData("FP2: Mibu Balloon of Soul - Palace Grounds, pool of water", "Mibu Balloon of Soul x3",
                           generic_pickup=True),
        SekiroLocationData("FP2: Dragon's Blood Droplet - left of Sanctuary idol", "Dragon's Blood Droplet",
                           generic_pickup=True),
        SekiroLocationData("FP2: Heavy Coin Purse - Feeding Grounds, bridge", "Heavy Coin Purse", generic_pickup=True),
        SekiroLocationData("FP2: Light Coin Purse - underwater, building overlooking headless", "Light Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("FP2: Lump of Grave Wax - underwater, building with Old Woman on roof", "Lump of Grave Wax",
                           generic_pickup=True),
        SekiroLocationData("FP2: Ako's Sugar - Feeding Grounds, behind building in back corner", "Ako's Sugar x2",
                           hidden=True, generic_pickup=True),
        SekiroLocationData("FP2: Ungo's Sugar - Feeding Grounds, up stairs from idol", "Ungo's Sugar x2",
                           generic_pickup=True),
        SekiroLocationData("FP2: Yashariku's Spiritfall - underwater, headless drop", "Yashariku's Spiritfall",
                           miniboss=True, headless=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, near first bridge, Carp drop", "Treasure Carp Scale",
                           static="08,0:52500972::", carp=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, further out from first bridge, Carp drop",
                           "Treasure Carp Scale", static="08,0:52500973::", carp=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, beneath Feeding Grounds, Carp drop",
                           "Treasure Carp Scale", static="08,0:52500974::", carp=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, right wall before building, Carp drop",
                           "Treasure Carp Scale", static="08,0:52500975::", carp=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, near first house of area, Carp drop",
                           "Treasure Carp Scale", static="08,0:52500976::", carp=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, under Sakura Branch, Carp drop",
                           "Treasure Carp Scale", static="08,0:52500977::", carp=True),
        SekiroLocationData("FP2: Treasure Carp Scale - underwater, middle of the lake, Carp drop",
                           "Treasure Carp Scale", static="08,0:52500978::", carp=True),
        SekiroLocationData("FP2: Gourd Seed - Palace Grounds, chest", "Gourd Seed", chest=True),
        SekiroLocationData("FP2: Prayer Bead - underwater, chest near giant fish skeleton", "Prayer Bead", chest=True),
    ],
    "Ashina Castle (Central Forces)": [
        # Missable if Blackhat Badger's quest is not followed
        SekiroLocationData("AC/C: Mibu Pilgrimage Balloon - complete Blackhat Badger quest", "Mibu Pilgrimage Balloon",
                           missable={MissableTypes.FULL_GAME}),
        SekiroLocationData("AC/C: Secret Passage Key - Emma", "Secret Passage Key", npc=True, progression=True),
        SekiroLocationData("AC/C: Fistful of Ash - courtyard before Old Grave idol", "Fistful of Ash",
                           generic_pickup=True),
        SekiroLocationData("AC/C: Ministry Dousing Powder - main stairway, middle", "Ministry Dousing Powder",
                           generic_pickup=True),
        SekiroLocationData("AC/C: Ako's Sugar - area right of main stairway", "Ako's Sugar x3", generic_pickup=True),
        SekiroLocationData("AC/C: Fulminated Mercury - main stairway, alcove on right", "Fulminated Mercury",
                           generic_pickup=True),
        SekiroLocationData("AC/C: Yashariku's Sugar - Isshin's dojo, near miniboss", "Yashariku's Sugar x2",
                           generic_pickup=True),
        SekiroLocationData("AC/C: Pellet - upper tower, before stairs to Ashina Dojo", "Pellet x3",
                           generic_pickup=True),
        SekiroLocationData("AC/C: Gokan's Sugar - courtyard left of Ashina Castle idol", "Gokan's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("AC/C: Adamantite Scrap - main stairway, top", "Adamantite Scrap x2", generic_pickup=True),
        SekiroLocationData("AC/C: Adamantite Scrap - upper tower, map room", "Adamantite Scrap", generic_pickup=True),
        SekiroLocationData("AC/C: Bundled Jizo Statue - path to serpent shrine, enemy drop", "Bundled Jizo Statue",
                           drop=True),
        SekiroLocationData("AC/C: Prayer Bead - Isshin's dojo, miniboss drop", "Prayer Bead", miniboss=True),
    ],
    "Ashina Outskirts (Central Forces)": [
        # Missable if Kotaro was not sent to Anayama
        SekiroLocationData("AO/C: Promissory Note - Anayama the Peddler", "Promissory Note",
                           missable={MissableTypes.FULL_GAME}, shop=True, conditional=True),
        SekiroLocationData("AO/C: Lapis Lazuli - Flames of Hatred, boss drop", "Lapis Lazuli x2", boss=True),
        SekiroLocationData("AO/C: Memory: Hatred Demon", "Memory: Hatred Demon", prominent=True, boss=True),
        SekiroLocationData("AO/C: Adamantite Scrap - near headless warning sign", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Adamantite Scrap - top of tower near Stairway idol", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Adamantite Scrap - gate before stairs to Inosuke's house", "Adamantite Scrap",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Fulminated Mercury - explosive crates after lookout building", "Fulminated Mercury",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Fulminated Mercury - explosive crates at tower near destroyed house",
                           "Fulminated Mercury", generic_pickup=True),
        SekiroLocationData("AO/C: Lump of Grave Wax - stairs leading to Tengu tower", "Lump of Grave Wax",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Lump of Grave Wax - base of second tower on cliffside", "Lump of Grave Wax",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Ministry Dousing Powder - after crossing rebuilt bridge",
                           "Ministry Dousing Powder x2", generic_pickup=True),
        SekiroLocationData("AO/C: Gachiin's Sugar - lookout building, middle room", "Gachiin's Sugar x2",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Heavy Coin Purse - lookout building, right room", "Heavy Coin Purse",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Pellet - left from base of tower near Stairway idol", "Pellet x2",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Fistful of Ash - base of tower near Stairway idol", "Fistful of Ash x3",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Gachiin's Sugar - behind Anayama's first shop", "Gachiin's Sugar x3",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Ministry Dousing Powder - explosive crates after Inosuke's house",
                           "Ministry Dousing Powder x2", generic_pickup=True),
        SekiroLocationData("AO/C: Pellet - destroyed house, second floor", "Pellet x3", generic_pickup=True),
        SekiroLocationData("AO/C: Dragon's Blood Droplet - inside Tengu tower, ground floor", "Dragon's Blood Droplet",
                           generic_pickup=True),
        SekiroLocationData("AO/C: Prayer Bead - courtyard before lookout building, miniboss drop", "Prayer Bead",
                           miniboss=True),
    ],
    "Ashina Reservoir (Central Forces)": [
        SekiroLocationData("AR/C: Memory: Saint Isshin", "Memory: Saint Isshin", prominent=True, boss=True,
                           conditional=True),
        SekiroLocationData("AR/C: Fulminated Mercury - behind miniboss against gate", "Fulminated Mercury",
                           generic_pickup=True),
        SekiroLocationData("AR/C: Pellet - under bridge before Secret Passage", "Pellet x3", generic_pickup=True),
        SekiroLocationData("AR/C: Ministry Dousing Powder - tree near miniboss", "Ministry Dousing Powder x2",
                           generic_pickup=True),
        SekiroLocationData("AR/C: Dragon Flash - final boss drop", "Dragon Flash", boss=True, conditional=True),
        SekiroLocationData("AR/C: Prayer Bead - miniboss drop", "Prayer Bead", miniboss=True),
    ],
}

for region in [
    "Hirata Estate (Father's Bell Charm)",
    "Fountainhead Palace (before underwater progression)",
    "Fountainhead Palace (underwater progression)",
    "Ashina Castle (Central Forces)",
    "Ashina Outskirts (Central Forces)",
    "Ashina Reservoir (Central Forces)",
]:
    for location in location_tables[region]:
        location.full_game = True

location_name_groups: dict[str, set[str]] = {
    # We could insert these locations automatically with setdefault(), but we set them up explicitly
    # instead so we can choose the ordering.
    "Prominent": set(),
    "Progression": set(),
    "Prayer Beads": set(),
    "Boss Rewards": set(),
    "Miniboss Rewards": set(),
    "Headless": set(),
    "Drops": set(),
    "Friendly": set(),
    "Prosthetics": set(),
    "Esoteric Texts": set(),
    "Skills": set(),
    "Upgrade": set(),
    "Treasure Carp Scales": set(),
    "Memories": set(),
    "Unique": set(),
    "Gourd Seeds": set(),
    "Miscellaneous": set(),
    "Hidden": set(),
    "Offering Box": set(),
    "Generic Pickups": set(),
    "Chests": set(),
}

location_descriptions = {
    "Prominent": "A small number of locations that are in very obvious locations. Mostly boss "
                 "drops. Ideal for setting as priority locations.",
    "Progression": "Locations containing items in vanilla which unlock other locations.",
    "Prayer Beads": "Locations containing Prayer Beads in vanilla.",
    "Gourd Seeds": "Locations containing Gourd Seeds in vanilla.",
    "Boss Rewards": "Boss drops. Bosses are strong enemies that drop memories.",
    "Miniboss Rewards": "Miniboss drops. Minibosses are enemies with unique health bars that do not drop memories.",
    "Headless": "Headless miniboss drops. These locations contain the spiritfall items in vanilla",
    "Drops": "Drops from anything other than (mini-)bosses or treasure carps. Includes NPCs and normal enemies.",
    "Friendly": "Locations containing items given by friendly NPCs as part of their quests or from "
                "non-violent interaction.",
    "Prosthetics": "Locations containing a prosthetic tool unlock item in vanilla.",
    "Esoteric Texts": "Locations containing an esoteric text item in vanilla.",
    "Skills": "Locations containing skills found as item drops, such as "
              "Shinobi Medicine or Ninjutsu Techniques.",
    "Upgrade": "Locations containing non-unique upgrade materials for prosthetic tools in vanilla.",
    "Treasure Carp Scales": "Locations containing treasure carp scales in vanilla.",
    "Memories": "Locations containing memories in vanilla.",
    "Unique": "Locations containing items which can be obtained once in a run, such as keys, notes, "
              "reusable items, prosthetics & unique upgrades.",
    "Miscellaneous": "Locations containing generic stackable items in vanilla, such as sugars, coin purses"
                     "mibu balloons, resistance buffs and so on.",
    "Hidden": "Locations that are particularly difficult to find, such as in crawl spaces, "
              "down hidden drops, behind walls and so on.",
    "Offering Box": "Locations containing items which move into the Offering Box after "
                    "becoming unavailable elsewhere.",
    "Generic Pickups": "Locations containing generic items that are picked up off the ground. Ground pickup locations "
                       "containing prosthetics, prayer beads and gourd seeds are still randomized. This also does not "
                       "include chests, as those are also special.",
    "Chests": "Locations that are found inside of chests."
}

location_dictionary: dict[str, SekiroLocationData] = {}
for location_name, location_table in location_tables.items():
    location_dictionary.update({location_data.name: location_data for location_data in location_table})

    for location_data in location_table:
        if not location_data.is_event:
            for group_name in location_data.location_groups():
                location_name_groups[group_name].add(location_data.name)

    # Allow entire locations to be added to location sets.
    if not location_name.endswith(" Shop"):
        location_name_groups[location_name] = set([
            location_data.name for location_data in location_table
            if not location_data.is_event
        ])

location_name_groups["Fountainhead Palace"] = (
    location_name_groups["Fountainhead Palace (before underwater progression)"]
    .union(location_name_groups["Fountainhead Palace (underwater progression)"])
)
del location_name_groups["Fountainhead Palace (before underwater progression)"]
del location_name_groups["Fountainhead Palace (underwater progression)"]
