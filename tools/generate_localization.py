#!/usr/bin/env python3
"""
Generate complete, verified bilingual (zhs + eng) STS2 localization JSON files
for WatcherMod using official titles & relic flavors from Slay the Spire 1's
desktop-1.0.jar and native STS2 SmartFormat matching each C# model's DynamicVars.
"""
import json
import zipfile
from pathlib import Path

JAR_PATH = Path(r"C:\Program Files (x86)\Steam\steamapps\common\SlayTheSpire\desktop-1.0.jar")
ROOT = Path(__file__).resolve().parent.parent
LOC_ZHS = ROOT / "WatcherMod" / "localization" / "zhs"
LOC_ENG = ROOT / "WatcherMod" / "localization" / "eng"
LOC_ZHS.mkdir(parents=True, exist_ok=True)
LOC_ENG.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, data: dict):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# Map: our ModelId entry (without WATCHERMOD-) -> (StS1 card key, zhs_desc, eng_desc)
# Every {Var} matches the exact CanonicalVars in src/Cards/**/*.cs
CARDS = {
    # Basic (4)
    "STRIKE_WATCHER": (
        "Strike_P",
        "造成{Damage:diff()}点伤害。",
        "Deal {Damage:diff()} damage.",
    ),
    "DEFEND_WATCHER": (
        "Defend_P",
        "获得{Block:diff()}点[gold]格挡[/gold]。",
        "Gain {Block:diff()} [gold]Block[/gold].",
    ),
    "ERUPTION": (
        "Eruption",
        "造成{Damage:diff()}点伤害。\n进入[gold]愤怒[/gold]。",
        "Deal {Damage:diff()} damage.\nEnter [gold]Wrath[/gold].",
    ),
    "VIGILANCE": (
        "Vigilance",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n进入[gold]平静[/gold]。",
        "Gain {Block:diff()} [gold]Block[/gold].\nEnter [gold]Calm[/gold].",
    ),
    # Common (19)
    "BOWLING_BASH": (
        "BowlingBash",
        "场上的每名敌人都会使你造成一次{Damage:diff()}点伤害。",
        "Deal {Damage:diff()} damage for each enemy in combat.",
    ),
    "CONSECRATE": (
        "Consecrate",
        "对所有敌人造成{Damage:diff()}点伤害。",
        "Deal {Damage:diff()} damage to ALL enemies.",
    ),
    "CRESCENDO": (
        "Crescendo",
        "进入[gold]愤怒[/gold]。",
        "Enter [gold]Wrath[/gold].",
    ),
    "CRUSH_JOINTS": (
        "CrushJoints",
        "造成{Damage:diff()}点伤害。\n如果你上一张打出的牌是技能牌，给予目标{VulnerablePower:diff()}层[gold]易伤[/gold]。",
        "Deal {Damage:diff()} damage.\nIf the previous card played was a Skill, apply {VulnerablePower:diff()} [gold]Vulnerable[/gold].",
    ),
    "CUT_THROUGH_FATE": (
        "CutThroughFate",
        "造成{Damage:diff()}点伤害。\n[gold]预见[/gold]{Scry:diff()}。\n抽{Cards:diff()}张牌。",
        "Deal {Damage:diff()} damage.\n[gold]Scry[/gold] {Scry:diff()}.\nDraw {Cards:diff()} card.",
    ),
    "EMPTY_BODY": (
        "EmptyBody",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n退出你的[gold]姿态[/gold]。",
        "Gain {Block:diff()} [gold]Block[/gold].\nExit your [gold]Stance[/gold].",
    ),
    "EMPTY_FIST": (
        "EmptyFist",
        "造成{Damage:diff()}点伤害。\n退出你的[gold]姿态[/gold]。",
        "Deal {Damage:diff()} damage.\nExit your [gold]Stance[/gold].",
    ),
    "EVALUATE": (
        "Evaluate",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n将一张[gold]洞见[/gold]洗入你的抽牌堆。",
        "Gain {Block:diff()} [gold]Block[/gold].\nShuffle an [gold]Insight[/gold] into your draw pile.",
    ),
    "FLURRY_OF_BLOWS": (
        "FlurryOfBlows",
        "造成{Damage:diff()}点伤害。\n每当你切换[gold]姿态[/gold]时，将这张牌从弃牌堆放回你的手牌。",
        "Deal {Damage:diff()} damage.\nWhenever you change [gold]Stances[/gold], return this from the discard pile to your hand.",
    ),
    "FLYING_SLEEVES": (
        "FlyingSleeves",
        "造成{Damage:diff()}点伤害{Repeat:diff()}次。",
        "Deal {Damage:diff()} damage {Repeat:diff()} times.",
    ),
    "FOLLOW_UP": (
        "FollowUp",
        "造成{Damage:diff()}点伤害。\n如果你上一张打出的牌是攻击牌，获得{Energy:energyIcons()}。",
        "Deal {Damage:diff()} damage.\nIf the previous card played was an Attack, gain {Energy:energyIcons()}.",
    ),
    "HALT": (
        "Halt",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n如果你处于[gold]愤怒[/gold]，额外获得{ExtraBlock:diff()}点[gold]格挡[/gold]。",
        "Gain {Block:diff()} [gold]Block[/gold].\nIf you are in [gold]Wrath[/gold], gain {ExtraBlock:diff()} additional [gold]Block[/gold].",
    ),
    "JUST_LUCKY": (
        "JustLucky",
        "[gold]预见[/gold]{Scry:diff()}。\n获得{Block:diff()}点[gold]格挡[/gold]。\n造成{Damage:diff()}点伤害。",
        "[gold]Scry[/gold] {Scry:diff()}.\nGain {Block:diff()} [gold]Block[/gold].\nDeal {Damage:diff()} damage.",
    ),
    "PRESSURE_POINTS": (
        "PathToVictory",
        "给予{MarkPower:diff()}层[gold]印记[/gold]。\n所有敌人失去等同于其[gold]印记[/gold]层数的生命值。",
        "Apply {MarkPower:diff()} [gold]Mark[/gold].\nALL enemies lose HP equal to their [gold]Mark[/gold].",
    ),
    "PROSTRATE": (
        "Prostrate",
        "获得{MantraPower:diff()}点[gold]真言[/gold]。\n获得{Block:diff()}点[gold]格挡[/gold]。",
        "Gain {MantraPower:diff()} [gold]Mantra[/gold].\nGain {Block:diff()} [gold]Block[/gold].",
    ),
    "PROTECT": (
        "Protect",
        "获得{Block:diff()}点[gold]格挡[/gold]。",
        "Gain {Block:diff()} [gold]Block[/gold].",
    ),
    "SASH_WHIP": (
        "SashWhip",
        "造成{Damage:diff()}点伤害。\n如果你上一张打出的牌是攻击牌，给予目标{WeakPower:diff()}层[gold]虚弱[/gold]。",
        "Deal {Damage:diff()} damage.\nIf the previous card played was an Attack, apply {WeakPower:diff()} [gold]Weak[/gold].",
    ),
    "THIRD_EYE": (
        "ThirdEye",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n[gold]预见[/gold]{Scry:diff()}。",
        "Gain {Block:diff()} [gold]Block[/gold].\n[gold]Scry[/gold] {Scry:diff()}.",
    ),
    "TRANQUILITY": (
        "ClearTheMind",
        "进入[gold]平静[/gold]。",
        "Enter [gold]Calm[/gold].",
    ),
    # Uncommon (35)
    "BATTLE_HYMN": (
        "BattleHymn",
        "在你的回合开始时，将{BattleHymnPower:diff()}张[gold]惩戒[/gold]加入你的手牌。",
        "At the start of your turn, add {BattleHymnPower:diff()} [gold]Smite[/gold] into your hand.",
    ),
    "CARVE_REALITY": (
        "CarveReality",
        "造成{Damage:diff()}点伤害。\n将一张[gold]惩戒[/gold]加入你的手牌。",
        "Deal {Damage:diff()} damage.\nAdd a [gold]Smite[/gold] into your hand.",
    ),
    "COLLECT": (
        "Collect",
        "将一张[gold]奇迹+[/gold]加入你的手牌，持续下 X 个回合（升级后为 X+1 个回合）。",
        "Put a [gold]Miracle+[/gold] into your hand at the start of your next X turns (X+1 when upgraded).",
    ),
    "CONCLUDE": (
        "Conclude",
        "对所有敌人造成{Damage:diff()}点伤害。\n结束你的回合。",
        "Deal {Damage:diff()} damage to ALL enemies.\nEnd your turn.",
    ),
    "DECEIVE_REALITY": (
        "DeceiveReality",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n将一张[gold]安全[/gold]加入你的手牌。",
        "Gain {Block:diff()} [gold]Block[/gold].\nAdd a [gold]Safety[/gold] into your hand.",
    ),
    "EMPTY_MIND": (
        "EmptyMind",
        "抽{Cards:diff()}张牌。\n退出你的[gold]姿态[/gold]。",
        "Draw {Cards:diff()} cards.\nExit your [gold]Stance[/gold].",
    ),
    "FASTING": (
        "Fasting2",
        "获得{StrengthPower:diff()}点[gold]力量[/gold]和{DexterityPower:diff()}点[gold]敏捷[/gold]。\n每回合开始时少获得{FastingEnergyDownPower:diff()}点能量。",
        "Gain {StrengthPower:diff()} [gold]Strength[/gold] and {DexterityPower:diff()} [gold]Dexterity[/gold].\nGain {FastingEnergyDownPower:diff()} less Energy at the start of each turn.",
    ),
    "FEAR_NO_EVIL": (
        "FearNoEvil",
        "造成{Damage:diff()}点伤害。\n如果目标意图攻击，进入[gold]平静[/gold]。",
        "Deal {Damage:diff()} damage.\nIf the enemy intends to Attack, enter [gold]Calm[/gold].",
    ),
    "FOREIGN_INFLUENCE": (
        "ForeignInfluence",
        "从3张任意颜色的随机攻击牌中选择1张加入你的手牌。（升级后本回合耗能为0。）",
        "Choose 1 of 3 Attacks of any color to add into your hand. (Costs 0 this turn when upgraded.)",
    ),
    "FORESIGHT": (
        "Wireheading",
        "在你的回合开始时，[gold]预见[/gold]{ForesightPower:diff()}。",
        "At the start of your turn, [gold]Scry[/gold] {ForesightPower:diff()}.",
    ),
    "INDIGNATION": (
        "Indignation",
        "如果你处于[gold]愤怒[/gold]，给予所有敌人{VulnerablePower:diff()}层[gold]易伤[/gold]；否则进入[gold]愤怒[/gold]。",
        "If you are in [gold]Wrath[/gold], apply {VulnerablePower:diff()} [gold]Vulnerable[/gold] to ALL enemies; otherwise enter [gold]Wrath[/gold].",
    ),
    "INNER_PEACE": (
        "InnerPeace",
        "如果你处于[gold]平静[/gold]，抽{Cards:diff()}张牌；否则进入[gold]平静[/gold]。",
        "If you are in [gold]Calm[/gold], draw {Cards:diff()} cards; otherwise enter [gold]Calm[/gold].",
    ),
    "LIKE_WATER": (
        "LikeWater",
        "在你的回合结束时，如果你处于[gold]平静[/gold]，获得{LikeWaterPower:diff()}点[gold]格挡[/gold]。",
        "At the end of your turn, if you are in [gold]Calm[/gold], gain {LikeWaterPower:diff()} [gold]Block[/gold].",
    ),
    "MEDITATE": (
        "Meditate",
        "从弃牌堆中选择{Cards:diff()}张牌放入手牌并[gold]保留[/gold]一回合。\n进入[gold]平静[/gold]。\n结束你的回合。",
        "Put {Cards:diff()} card(s) from your discard pile into your hand and [gold]Retain[/gold] them this turn.\nEnter [gold]Calm[/gold].\nEnd your turn.",
    ),
    "MENTAL_FORTRESS": (
        "MentalFortress",
        "每当你切换[gold]姿态[/gold]时，获得{MentalFortressPower:diff()}点[gold]格挡[/gold]。",
        "Whenever you change [gold]Stances[/gold], gain {MentalFortressPower:diff()} [gold]Block[/gold].",
    ),
    "NIRVANA": (
        "Nirvana",
        "每当你[gold]预见[/gold]时，获得{NirvanaPower:diff()}点[gold]格挡[/gold]。",
        "Whenever you [gold]Scry[/gold], gain {NirvanaPower:diff()} [gold]Block[/gold].",
    ),
    "PERSEVERANCE": (
        "Perseverance",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n每次被[gold]保留[/gold]时，在本场战斗中其格挡值增加{Increase:diff()}。",
        "Gain {Block:diff()} [gold]Block[/gold].\nWhen [gold]Retained[/gold], increase its Block by {Increase:diff()} this combat.",
    ),
    "PRAY": (
        "Pray",
        "获得{MantraPower:diff()}点[gold]真言[/gold]。\n将一张[gold]洞见[/gold]洗入你的抽牌堆。",
        "Gain {MantraPower:diff()} [gold]Mantra[/gold].\nShuffle an [gold]Insight[/gold] into your draw pile.",
    ),
    "REACH_HEAVEN": (
        "ReachHeaven",
        "造成{Damage:diff()}点伤害。\n将一张[gold]穿破暴力[/gold]洗入你的抽牌堆。",
        "Deal {Damage:diff()} damage.\nShuffle a [gold]Through Violence[/gold] into your draw pile.",
    ),
    "RUSHDOWN": (
        "Adaptation",
        "每当你进入[gold]愤怒[/gold]时，抽{RushdownPower:diff()}张牌。",
        "Whenever you enter [gold]Wrath[/gold], draw {RushdownPower:diff()} cards.",
    ),
    "SANCTITY": (
        "Sanctity",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n如果你上一张打出的牌是技能牌，抽{Cards:diff()}张牌。",
        "Gain {Block:diff()} [gold]Block[/gold].\nIf the previous card played was a Skill, draw {Cards:diff()} cards.",
    ),
    "SANDS_OF_TIME": (
        "SandsOfTime",
        "造成{Damage:diff()}点伤害。\n每次被[gold]保留[/gold]时，在本场战斗中其耗能减少1。",
        "Deal {Damage:diff()} damage.\nWhen [gold]Retained[/gold], lower its cost by 1 this combat.",
    ),
    "SIGNATURE_MOVE": (
        "SignatureMove",
        "只有在手牌中没有其他攻击牌时才能打出。\n造成{Damage:diff()}点伤害。",
        "Can only be played if this is the only Attack in your hand.\nDeal {Damage:diff()} damage.",
    ),
    "SIMMERING_FURY": (
        "Vengeance",
        "在你的下回合开始时，进入[gold]愤怒[/gold]并抽{SimmeringFuryPower:diff()}张牌。",
        "At the start of your next turn, enter [gold]Wrath[/gold] and draw {SimmeringFuryPower:diff()} cards.",
    ),
    "STUDY": (
        "Study",
        "在你的回合结束时，将{StudyPower:diff()}张[gold]洞见[/gold]洗入你的抽牌堆。",
        "At the end of your turn, shuffle {StudyPower:diff()} [gold]Insight[/gold] into your draw pile.",
    ),
    "SWIVEL": (
        "Swivel",
        "获得{Block:diff()}点[gold]格挡[/gold]。\n你打出的下一张攻击牌耗能为0。",
        "Gain {Block:diff()} [gold]Block[/gold].\nThe next Attack you play costs 0.",
    ),
    "TALK_TO_THE_HAND": (
        "TalkToTheHand",
        "造成{Damage:diff()}点伤害。\n每当该目标受到攻击伤害时，攻击者获得{TalkToTheHandPower:diff()}点[gold]格挡[/gold]。",
        "Deal {Damage:diff()} damage.\nWhenever you attack this enemy, gain {TalkToTheHandPower:diff()} [gold]Block[/gold].",
    ),
    "TANTRUM": (
        "Tantrum",
        "造成{Damage:diff()}点伤害{Repeat:diff()}次。\n进入[gold]愤怒[/gold]。\n将这张牌洗入你的抽牌堆。",
        "Deal {Damage:diff()} damage {Repeat:diff()} times.\nEnter [gold]Wrath[/gold].\nShuffle this card into your draw pile.",
    ),
    "WALLOP": (
        "Wallop",
        "造成{Damage:diff()}点伤害。\n获得等同于未被格挡伤害的[gold]格挡[/gold]。",
        "Deal {Damage:diff()} damage.\nGain [gold]Block[/gold] equal to unblocked damage dealt.",
    ),
    "WAVE_OF_THE_HAND": (
        "WaveOfTheHand",
        "本回合内，每当你获得[gold]格挡[/gold]时，给予所有敌人{WaveOfTheHandPower:diff()}层[gold]虚弱[/gold]。",
        "Whenever you gain [gold]Block[/gold] this turn, apply {WaveOfTheHandPower:diff()} [gold]Weak[/gold] to ALL enemies.",
    ),
    "WEAVE": (
        "Weave",
        "造成{Damage:diff()}点伤害。\n每当你[gold]预见[/gold]时，将这张牌从弃牌堆放回你的手牌。",
        "Deal {Damage:diff()} damage.\nWhenever you [gold]Scry[/gold], return this from the discard pile to your hand.",
    ),
    "WHEEL_KICK": (
        "WheelKick",
        "造成{Damage:diff()}点伤害。\n抽{Cards:diff()}张牌。",
        "Deal {Damage:diff()} damage.\nDraw {Cards:diff()} cards.",
    ),
    "WINDMILL_STRIKE": (
        "WindmillStrike",
        "造成{Damage:diff()}点伤害。\n每次被[gold]保留[/gold]时，在本场战斗中其伤害增加{Increase:diff()}。",
        "Deal {Damage:diff()} damage.\nWhen [gold]Retained[/gold], increase its damage by {Increase:diff()} this combat.",
    ),
    "WORSHIP": (
        "Worship",
        "获得{MantraPower:diff()}点[gold]真言[/gold]。",
        "Gain {MantraPower:diff()} [gold]Mantra[/gold].",
    ),
    "WREATH_OF_FLAME": (
        "WreathOfFlame",
        "你的下一张攻击牌额外造成{VigorPower:diff()}点伤害。",
        "Your next Attack deals {VigorPower:diff()} additional damage.",
    ),
    # Rare (17)
    "ALPHA": (
        "Alpha",
        "将一张[gold]贝塔[/gold]洗入你的抽牌堆。",
        "Shuffle a [gold]Beta[/gold] into your draw pile.",
    ),
    "BLASPHEMY": (
        "Blasphemy",
        "进入[gold]神格[/gold]。\n下回合开始时，你会死亡。",
        "Enter [gold]Divinity[/gold].\nDie next turn.",
    ),
    "BRILLIANCE": (
        "Brilliance",
        "造成{CalculationBase:diff()}点伤害。\n本场战斗每获得1点[gold]真言[/gold]，伤害+1。（当前：{CalculatedDamage:diff()}）",
        "Deal {CalculationBase:diff()} damage.\nDeals additional damage for all [gold]Mantra[/gold] gained this combat. (Currently: {CalculatedDamage:diff()})",
    ),
    "CONJURE_BLADE": (
        "ConjureBlade",
        "将一张[gold]灭除[/gold]洗入你的抽牌堆（攻击次数为 X，升级后为 X+1）。",
        "Shuffle an [gold]Expunger[/gold] into your draw pile (hits X times, X+1 when upgraded).",
    ),
    "DEUS_EX_MACHINA": (
        "DeusExMachina",
        "当你抽到这张牌时，将其[gold]消耗[/gold]并将{Cards:diff()}张[gold]奇迹[/gold]加入你的手牌。",
        "When you draw this card, add {Cards:diff()} [gold]Miracles[/gold] into your hand and [gold]Exhaust[/gold].",
    ),
    "DEVA_FORM": (
        "DevaForm",
        "在你的回合开始时获得1点能量，每回合额外增加{DevaFormPower:diff()}点。",
        "At the start of your turn, gain Energy and increase this gain by {DevaFormPower:diff()}.",
    ),
    "DEVOTION": (
        "Devotion",
        "在你的回合开始时，获得{DevotionPower:diff()}点[gold]真言[/gold]。",
        "At the start of your turn, gain {DevotionPower:diff()} [gold]Mantra[/gold].",
    ),
    "ESTABLISHMENT": (
        "Establishment",
        "每当一张牌被[gold]保留[/gold]时，在本场战斗中其耗能减少{EstablishmentPower:diff()}。",
        "Whenever a card is [gold]Retained[/gold], lower its cost by {EstablishmentPower:diff()} this combat.",
    ),
    "JUDGMENT": (
        "Judgement",
        "如果敌人的生命值不高于{Threshold:diff()}，将其生命值变为0。",
        "If the enemy has {Threshold:diff()} or less HP, set their HP to 0.",
    ),
    "LESSON_LEARNED": (
        "LessonLearned",
        "造成{Damage:diff()}点伤害。\n如果[gold]斩杀[/gold]了目标，随机升级牌组中的一张牌。",
        "Deal {Damage:diff()} damage.\nIf Fatal, [gold]Upgrade[/gold] a random card in your deck.",
    ),
    "MASTER_REALITY": (
        "MasterReality",
        "每当一张牌在战斗中被生成时，将其[gold]升级[/gold]。",
        "Whenever a card is created during combat, [gold]Upgrade[/gold] it.",
    ),
    "OMNISCIENCE": (
        "Omniscience",
        "从抽牌堆中选择1张牌，打出两次并[gold]消耗[/gold]。",
        "Choose a card in your draw pile. Play it twice and [gold]Exhaust[/gold] it.",
    ),
    "RAGNAROK": (
        "Ragnarok",
        "随机对敌人造成{Damage:diff()}点伤害{Repeat:diff()}次。",
        "Deal {Damage:diff()} damage to a random enemy {Repeat:diff()} times.",
    ),
    "SCRAWL": (
        "Scrawl",
        "抽牌直到手牌数量达到上限。",
        "Draw cards until your hand is full.",
    ),
    "SPIRIT_SHIELD": (
        "SpiritShield",
        "手牌中每有另一张牌，获得{CalculationExtra:diff()}点[gold]格挡[/gold]。（当前：{CalculatedBlock:diff()}）",
        "Gain {CalculationExtra:diff()} [gold]Block[/gold] for each other card in your hand. (Currently: {CalculatedBlock:diff()})",
    ),
    "VAULT": (
        "Vault",
        "结束你的回合，并在这之后立即获得一个额外回合。",
        "Take an extra turn after this one. End your turn.",
    ),
    "WISH": (
        "Wish",
        "选择获得：[gold]力量[/gold]、[gold]金币[/gold]或[gold]多层护甲[/gold]。",
        "Choose one: Gain [gold]Strength[/gold], [gold]Gold[/gold], or [gold]Plating[/gold].",
    ),
    # Tokens (8)
    "MIRACLE": (
        "Miracle",
        "获得{Energy:energyIcons()}。",
        "Gain {Energy:energyIcons()}.",
    ),
    "SMITE": (
        "Smite",
        "造成{Damage:diff()}点伤害。",
        "Deal {Damage:diff()} damage.",
    ),
    "SAFETY": (
        "Safety",
        "获得{Block:diff()}点[gold]格挡[/gold]。",
        "Gain {Block:diff()} [gold]Block[/gold].",
    ),
    "INSIGHT": (
        "Insight",
        "抽{Cards:diff()}张牌。",
        "Draw {Cards:diff()} cards.",
    ),
    "THROUGH_VIOLENCE": (
        "ThroughViolence",
        "造成{Damage:diff()}点伤害。",
        "Deal {Damage:diff()} damage.",
    ),
    "EXPUNGER": (
        "Expunger",
        "造成{Damage:diff()}点伤害{Repeat:diff()}次。",
        "Deal {Damage:diff()} damage {Repeat:diff()} times.",
    ),
    "BETA": (
        "Beta",
        "将一张[gold]欧米茄[/gold]洗入你的抽牌堆。",
        "Shuffle an [gold]Omega[/gold] into your draw pile.",
    ),
    "OMEGA": (
        "Omega",
        "在你的回合结束时，对所有敌人造成{OmegaPower:diff()}点伤害。",
        "At the end of your turn, deal {OmegaPower:diff()} damage to ALL enemies.",
    ),
    # Choice options (5)
    "BECOME_ALMIGHTY_OPTION": (
        "BecomeAlmighty",
        "获得{StrengthPower:diff()}点[gold]力量[/gold]。",
        "Gain {StrengthPower:diff()} [gold]Strength[/gold].",
    ),
    "FAME_AND_FORTUNE_OPTION": (
        "FameAndFortune",
        "获得{Gold:diff()}[gold]金币[/gold]。",
        "Gain {Gold:diff()} [gold]Gold[/gold].",
    ),
    "LIVE_FOREVER_OPTION": (
        "LiveForever",
        "获得{PlatingPower:diff()}层[gold]镀层[/gold]。",
        "Gain {PlatingPower:diff()} [gold]Plating[/gold].",
    ),
    "CHOOSE_CALM_OPTION": (
        None,
        "进入[gold]平静[/gold]。",
        "Enter [gold]Calm[/gold].",
    ),
    "CHOOSE_WRATH_OPTION": (
        None,
        "进入[gold]愤怒[/gold]。",
        "Enter [gold]Wrath[/gold].",
    ),
}

POWERS = {
    "CALM_STANCE_POWER": ("平静", "平静姿态：退出时获得2点能量。", "处于平静姿态。退出时获得[blue]2[/blue]点能量。", "Calm", "Calm Stance: Gain 2 Energy when exiting.", "In Calm Stance. Gain [blue]2[/blue] Energy when exiting."),
    "WRATH_STANCE_POWER": ("愤怒", "愤怒姿态：造成和受到的攻击伤害翻倍。", "处于愤怒姿态。造成和受到的攻击伤害[blue]×2[/blue]。", "Wrath", "Wrath Stance: Deal and receive double Attack damage.", "In Wrath Stance. Deal and receive [blue]2x[/blue] Attack damage."),
    "DIVINITY_STANCE_POWER": ("神格", "神格姿态：造成3倍攻击伤害；进入时得3能量，下回合开始退出。", "处于神格姿态。造成的攻击伤害[blue]×3[/blue]。下回合开始时退出。", "Divinity", "Divinity Stance: Deal triple Attack damage; gain 3 Energy on enter; exit next turn.", "In Divinity Stance. Deal [blue]3x[/blue] Attack damage. Exit at start of next turn."),
    "MANTRA_POWER": ("真言", "攒满10点真言时进入神格。", "当前拥有[blue]{Amount}[/blue]点真言。达到[blue]10[/blue]点时进入[gold]神格[/gold]。", "Mantra", "Enter Divinity when reaching 10 Mantra.", "You have [blue]{Amount}[/blue] Mantra. Enter [gold]Divinity[/gold] at [blue]10[/blue]."),
    "MARK_POWER": ("印记", "每次触发印记时失去等量生命值。", "每当印记触发时，失去[blue]{Amount}[/blue]点生命值。", "Mark", "Lose HP equal to Mark when triggered.", "Lose [blue]{Amount}[/blue] HP whenever Mark is triggered."),
    "MENTAL_FORTRESS_POWER": ("精神堡垒", "切换姿态时获得格挡。", "每当你切换[gold]姿态[/gold]时，获得[blue]{Amount}[/blue]点[gold]格挡[/gold]。", "Mental Fortress", "Gain Block when changing Stances.", "Whenever you change [gold]Stances[/gold], gain [blue]{Amount}[/blue] [gold]Block[/gold]."),
    "RUSHDOWN_POWER": ("急躁", "进入愤怒时抽牌。", "每当你进入[gold]愤怒[/gold]时，抽[blue]{Amount}[/blue]张牌。", "Rushdown", "Draw cards when entering Wrath.", "Whenever you enter [gold]Wrath[/gold], draw [blue]{Amount}[/blue] cards."),
    "LIKE_WATER_POWER": ("如水", "回合结束若处于平静则获得格挡。", "回合结束时，若处于[gold]平静[/gold]，获得[blue]{Amount}[/blue]点[gold]格挡[/gold]。", "Like Water", "Gain Block at end of turn if in Calm.", "At the end of your turn, if in [gold]Calm[/gold], gain [blue]{Amount}[/blue] [gold]Block[/gold]."),
    "FORESIGHT_POWER": ("先见之明", "回合开始时预见。", "在你的回合开始时，[gold]预见[/gold][blue]{Amount}[/blue]。", "Foresight", "Scry at start of turn.", "At the start of your turn, [gold]Scry[/gold] [blue]{Amount}[/blue]."),
    "NIRVANA_POWER": ("涅槃", "预见时获得格挡。", "每当你[gold]预见[/gold]时，获得[blue]{Amount}[/blue]点[gold]格挡[/gold]。", "Nirvana", "Gain Block whenever you Scry.", "Whenever you [gold]Scry[/gold], gain [blue]{Amount}[/blue] [gold]Block[/gold]."),
    "BATTLE_HYMN_POWER": ("战歌", "回合开始时将惩戒加入手牌。", "在你的回合开始时，将[blue]{Amount}[/blue]张[gold]惩戒[/gold]加入手牌。", "Battle Hymn", "Add Smite into your hand each turn.", "At the start of your turn, add [blue]{Amount}[/blue] [gold]Smite[/gold] into your hand."),
    "STUDY_POWER": ("研习", "回合结束时将洞见洗入抽牌堆。", "在你的回合结束时，将[blue]{Amount}[/blue]张[gold]洞见[/gold]洗入抽牌堆。", "Study", "Shuffle Insight into your draw pile each turn.", "At the end of your turn, shuffle [blue]{Amount}[/blue] [gold]Insight[/gold] into your draw pile."),
    "DEVOTION_POWER": ("虔诚", "回合开始时获得真言。", "在你的回合开始时，获得[blue]{Amount}[/blue]点[gold]真言[/gold]。", "Devotion", "Gain Mantra each turn.", "At the start of your turn, gain [blue]{Amount}[/blue] [gold]Mantra[/gold]."),
    "DEVA_FORM_POWER": ("天神形态", "每回合开始获得递增的能量。", "每回合开始获得能量，且每回合额外增加[blue]{Amount}[/blue]点。", "Deva Form", "Gain increasing Energy each turn.", "Gain Energy each turn, increasing by [blue]{Amount}[/blue] every turn."),
    "ESTABLISHMENT_POWER": ("确立", "保留牌时降低其本场战斗耗能。", "每当牌被[gold]保留[/gold]时，本场战斗耗能-[blue]{Amount}[/blue]。", "Establishment", "Retained cards cost less this combat.", "Whenever a card is [gold]Retained[/gold], reduce its cost by [blue]{Amount}[/blue] this combat."),
    "MASTER_REALITY_POWER": ("掌控现实", "战斗中生成的牌自动升级。", "每当战斗中生成卡牌时，将其[gold]升级[/gold]。", "Master Reality", "Created cards in combat are Upgraded.", "Whenever a card is created during combat, [gold]Upgrade[/gold] it."),
    "OMEGA_POWER": ("欧米茄", "回合结束时对所有敌人造成伤害。", "在你的回合结束时，对所有敌人造成[blue]{Amount}[/blue]点伤害。", "Omega", "Deal damage to ALL enemies at end of turn.", "At the end of your turn, deal [blue]{Amount}[/blue] damage to ALL enemies."),
    "FASTING_ENERGY_DOWN_POWER": ("斋戒", "每回合最大能量减少。", "每回合少获得[blue]{Amount}[/blue]点能量。", "Fasting", "Gain less Energy each turn.", "Gain [blue]{Amount}[/blue] less Energy at the start of each turn."),
    "COLLECT_MIRACLE_POWER": ("收集", "接下来数回合开始时将奇迹+加入手牌。", "在接下来[blue]{Amount}[/blue]个回合开始时，将一张[gold]奇迹+[/gold]加入手牌。", "Collect", "Add Miracle+ to hand at start of next turns.", "At the start of your next [blue]{Amount}[/blue] turn(s), add a [gold]Miracle+[/gold] into your hand."),
    "SIMMERING_FURY_POWER": ("积怒", "下回合开始进入愤怒并抽牌。", "下回合开始时，进入[gold]愤怒[/gold]并抽[blue]{Amount}[/blue]张牌。", "Simmering Fury", "Enter Wrath and draw next turn.", "At the start of your next turn, enter [gold]Wrath[/gold] and draw [blue]{Amount}[/blue] cards."),
    "SWIVEL_FREE_ATTACK_POWER": ("自由攻击", "下张攻击牌耗能为0。", "接下来打出的[blue]{Amount}[/blue]张攻击牌耗能为0。", "Free Attack", "Next Attack costs 0.", "Your next [blue]{Amount}[/blue] Attack(s) cost 0."),
    "TALK_TO_THE_HAND_POWER": ("格挡返还", "受到攻击伤害时攻击者获得格挡。", "受到攻击伤害时，攻击者获得[blue]{Amount}[/blue]点[gold]格挡[/gold]。", "Block Return", "Attacker gains Block on Attack damage.", "Whenever attacked, the attacker gains [blue]{Amount}[/blue] [gold]Block[/gold]."),
    "WAVE_OF_THE_HAND_POWER": ("挥手", "本回合获得格挡时给予所有敌人虚弱。", "本回合每当你获得[gold]格挡[/gold]时，给予所有敌人[blue]{Amount}[/blue]层[gold]虚弱[/gold]。", "Wave of the Hand", "Apply Weak to all enemies when gaining Block this turn.", "Whenever you gain [gold]Block[/gold] this turn, apply [blue]{Amount}[/blue] [gold]Weak[/gold] to ALL enemies."),
    "BLASPHEMER_POWER": ("亵渎", "下回合开始时死亡。", "在你的下回合开始时，你会死亡。", "Blasphemer", "Die at the start of your next turn.", "At the start of your next turn, you die."),
    "VAULT_EXTRA_TURN_POWER": ("腾跃", "立即获得一个额外回合。", "回合结束后立即开始你的额外回合。", "Extra Turn", "Take an extra turn after this one.", "Take an extra turn immediately after this one."),
}

RELICS = {
    "PURE_WATER": ("PureWater", "每场战斗开始时，将一张[gold]奇迹[/gold]加入你的手牌。", "At the start of each combat, add a [gold]Miracle[/gold] into your hand."),
    "HOLY_WATER": ("HolyWater", "替换[gold]至纯之水[/gold]。每场战斗开始时，将3张[gold]奇迹[/gold]加入你的手牌。", "Replaces [gold]Pure Water[/gold]. At the start of each combat, add 3 [gold]Miracles[/gold] into your hand."),
    "DAMARU": ("Damaru", "在你的回合开始时，获得1点[gold]真言[/gold]。", "At the start of your turn, gain 1 [gold]Mantra[/gold]."),
    "DUALITY": ("Yang", "每当你打出一张攻击牌时，本回合临时获得1点[gold]敏捷[/gold]。", "Whenever you play an Attack, gain 1 temporary [gold]Dexterity[/gold] this turn."),
    "TEARDROP_LOCKET": ("TeardropLocket", "每场战斗开始时，进入[gold]平静[/gold]。", "Start each combat in [gold]Calm[/gold]."),
    "CLOAK_CLASP": ("CloakClasp", "在你的回合结束时，手牌中每有一张牌，获得1点[gold]格挡[/gold]。", "At the end of your turn, gain 1 [gold]Block[/gold] for each card in your hand."),
    "GOLDEN_EYE": ("GoldenEye", "每次[gold]预见[/gold]时，额外预见2张牌。", "Whenever you [gold]Scry[/gold], Scry 2 additional cards."),
    "VIOLET_LOTUS": ("VioletLotus", "每当你退出[gold]平静[/gold]时，额外获得1点能量。", "Whenever you exit [gold]Calm[/gold], gain an additional Energy."),
    "MELANGE": ("Melange", "每当你洗牌时，[gold]预见[/gold]3。", "Whenever you shuffle your draw pile, [gold]Scry[/gold] 3."),
}

POTIONS = {
    "BOTTLED_MIRACLE": ("BottledMiracle", "将2张[gold]奇迹[/gold]加入你的手牌。", "选择目标。", "Add 2 [gold]Miracles[/gold] into your hand.", "Choose target."),
    "STANCE_POTION": ("StancePotion", "进入[gold]平静[/gold]或[gold]愤怒[/gold]。", "选择一种姿态。", "Enter [gold]Calm[/gold] or [gold]Wrath[/gold].", "Choose a stance."),
    "AMBROSIA": ("Ambrosia", "进入[gold]神格[/gold]。", "选择目标。", "Enter [gold]Divinity[/gold].", "Choose target."),
}


def main():
    with zipfile.ZipFile(JAR_PATH) as z:
        s1_cards_zhs = json.loads(z.read("localization/zhs/cards.json").decode("utf-8-sig"))
        s1_cards_eng = json.loads(z.read("localization/eng/cards.json").decode("utf-8-sig"))
        s1_rel_zhs = json.loads(z.read("localization/zhs/relics.json").decode("utf-8-sig"))
        s1_rel_eng = json.loads(z.read("localization/eng/relics.json").decode("utf-8-sig"))
        s1_pot_zhs = json.loads(z.read("localization/zhs/potions.json").decode("utf-8-sig"))
        s1_pot_eng = json.loads(z.read("localization/eng/potions.json").decode("utf-8-sig"))

    # cards.json
    cards_zhs, cards_eng = {}, {}
    fallback_titles = {
        "CHOOSE_CALM_OPTION": ("平静", "Calm"),
        "CHOOSE_WRATH_OPTION": ("愤怒", "Wrath"),
    }
    for entry, (s1k, zd, ed) in CARDS.items():
        pid = f"WATCHERMOD-{entry}"
        if s1k:
            zt = s1_cards_zhs[s1k]["NAME"]
            et = s1_cards_eng[s1k]["NAME"]
        else:
            zt, et = fallback_titles[entry]
        cards_zhs[f"{pid}.title"] = zt
        cards_zhs[f"{pid}.description"] = zd
        cards_eng[f"{pid}.title"] = et
        cards_eng[f"{pid}.description"] = ed

    cards_zhs["WATCHERMOD-MEDITATE.selectionScreenPrompt"] = "选择要放入手牌并保留的牌。"
    cards_eng["WATCHERMOD-MEDITATE.selectionScreenPrompt"] = "Choose card(s) to put into your hand and Retain."
    cards_zhs["WATCHERMOD-OMNISCIENCE.selectionScreenPrompt"] = "选择要打出两次并消耗的牌。"
    cards_eng["WATCHERMOD-OMNISCIENCE.selectionScreenPrompt"] = "Choose a card to play twice and Exhaust."
    write_json(LOC_ZHS / "cards.json", cards_zhs)
    write_json(LOC_ENG / "cards.json", cards_eng)

    # powers.json
    pow_zhs, pow_eng = {}, {}
    for entry, (zt, zd, zsd, et, ed, esd) in POWERS.items():
        pid = f"WATCHERMOD-{entry}"
        pow_zhs[f"{pid}.title"] = zt
        pow_zhs[f"{pid}.description"] = zd
        pow_zhs[f"{pid}.smartDescription"] = zsd
        pow_eng[f"{pid}.title"] = et
        pow_eng[f"{pid}.description"] = ed
        pow_eng[f"{pid}.smartDescription"] = esd
    write_json(LOC_ZHS / "powers.json", pow_zhs)
    write_json(LOC_ENG / "powers.json", pow_eng)

    # relics.json
    rel_zhs = {"SEA_GLASS.WATCHERMOD-WATCHER_CHARACTER.title": "紫莲玻璃"}
    rel_eng = {"SEA_GLASS.WATCHERMOD-WATCHER_CHARACTER.title": "Lotus Glass"}
    for entry, (s1k, zd, ed) in RELICS.items():
        pid = f"WATCHERMOD-{entry}"
        rel_zhs[f"{pid}.title"] = s1_rel_zhs[s1k]["NAME"]
        rel_zhs[f"{pid}.description"] = zd
        rel_zhs[f"{pid}.flavor"] = s1_rel_zhs[s1k]["FLAVOR"]
        rel_eng[f"{pid}.title"] = s1_rel_eng[s1k]["NAME"]
        rel_eng[f"{pid}.description"] = ed
        rel_eng[f"{pid}.flavor"] = s1_rel_eng[s1k]["FLAVOR"]
    write_json(LOC_ZHS / "relics.json", rel_zhs)
    write_json(LOC_ENG / "relics.json", rel_eng)

    # potions.json
    pot_zhs, pot_eng = {}, {}
    for entry, (s1k, zd, zp, ed, ep) in POTIONS.items():
        pid = f"WATCHERMOD-{entry}"
        pot_zhs[f"{pid}.title"] = s1_pot_zhs[s1k]["NAME"]
        pot_zhs[f"{pid}.description"] = zd
        pot_zhs[f"{pid}.selectionScreenPrompt"] = zp
        pot_eng[f"{pid}.title"] = s1_pot_eng[s1k]["NAME"]
        pot_eng[f"{pid}.description"] = ed
        pot_eng[f"{pid}.selectionScreenPrompt"] = ep
    write_json(LOC_ZHS / "potions.json", pot_zhs)
    write_json(LOC_ENG / "potions.json", pot_eng)

    # static_hover_tips.json
    write_json(LOC_ZHS / "static_hover_tips.json", {
        "WATCHERMOD-CALM.title": "平静",
        "WATCHERMOD-CALM.description": "姿态。退出此姿态时获得2点能量。",
        "WATCHERMOD-WRATH.title": "愤怒",
        "WATCHERMOD-WRATH.description": "姿态。造成和受到的攻击伤害翻倍。",
        "WATCHERMOD-DIVINITY.title": "神格",
        "WATCHERMOD-DIVINITY.description": "姿态。进入时获得3点能量，造成3倍攻击伤害；下回合开始时退出。",
        "WATCHERMOD-MANTRA.title": "真言",
        "WATCHERMOD-MANTRA.description": "累积达到10点时进入[gold]神格[/gold]。",
        "WATCHERMOD-MARK.title": "印记",
        "WATCHERMOD-MARK.description": "当印记被触发时，目标失去等同于印记层数的生命值。",
    })
    write_json(LOC_ENG / "static_hover_tips.json", {
        "WATCHERMOD-CALM.title": "Calm",
        "WATCHERMOD-CALM.description": "Stance. Upon exiting this Stance, gain 2 Energy.",
        "WATCHERMOD-WRATH.title": "Wrath",
        "WATCHERMOD-WRATH.description": "Stance. Deal and receive double Attack damage.",
        "WATCHERMOD-DIVINITY.title": "Divinity",
        "WATCHERMOD-DIVINITY.description": "Stance. Gain 3 Energy on enter and deal triple Attack damage. Exit at start of next turn.",
        "WATCHERMOD-MANTRA.title": "Mantra",
        "WATCHERMOD-MANTRA.description": "When you obtain 10 Mantra, enter [gold]Divinity[/gold].",
        "WATCHERMOD-MARK.title": "Mark",
        "WATCHERMOD-MARK.description": "When triggered, the enemy loses HP equal to its Mark.",
    })

    # ancients.json
    write_json(LOC_ZHS / "ancients.json", {
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-0r.char": "我此行不为征服，只为评估。",
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-0r.next": "继续",
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-1r.ancient": "那便让我看看，你的双眼究竟能望见多远。",
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-attack": "Both",
    })
    write_json(LOC_ENG / "ancients.json", {
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-0r.char": "I come not to conquer, only to evaluate.",
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-0r.next": "Continue",
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-1r.ancient": "Then let us see how far your eyes truly reach.",
        "THE_ARCHITECT.talk.WATCHERMOD-WATCHER_CHARACTER.0-attack": "Both",
    })

    # events.json
    write_json(LOC_ZHS / "events.json", {
        "COLORFUL_PHILOSOPHERS.pages.INITIAL.options.CARD_POOL∴WATCHERMOD-WATCHER_CARD_POOL.title": "紫色",
        "COLORFUL_PHILOSOPHERS.pages.INITIAL.options.CARD_POOL∴WATCHERMOD-WATCHER_CARD_POOL.description": "获得观者的卡牌。",
    })
    write_json(LOC_ENG / "events.json", {
        "COLORFUL_PHILOSOPHERS.pages.INITIAL.options.CARD_POOL∴WATCHERMOD-WATCHER_CARD_POOL.title": "Purple",
        "COLORFUL_PHILOSOPHERS.pages.INITIAL.options.CARD_POOL∴WATCHERMOD-WATCHER_CARD_POOL.description": "Gain cards from the Watcher.",
    })

    print(f"Generated localization: {len(CARDS)} cards, {len(POWERS)} powers, {len(RELICS)} relics, {len(POTIONS)} potions (zhs + eng)")


if __name__ == "__main__":
    main()
