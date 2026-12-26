using BaseLib.Abstracts;
using BaseLib.Utils.NodeFactories;
using Godot;
using MegaCrit.Sts2.Core.Entities.Characters;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Nodes.Combat;
using WatcherMod.Cards.Basic;
using WatcherMod.Extensions;
using WatcherMod.Relics;

namespace WatcherMod.Character;

public class WatcherCharacter : PlaceholderCharacterModel
{
    public const string CharacterId = "WATCHER";
    public static readonly Color PurpleColor = new("a855f7");

    public override string PlaceholderID => "silent";

    public override NCreatureVisuals? CreateCustomVisuals()
    {
        var path = "watcher_combat.png".CharacterUiPath();
        if (ResourceLoader.Exists(path))
        {
            var tex = ResourceLoader.Load<Texture2D>(path);
            if (tex != null)
                return NodeFactory<NCreatureVisuals>.CreateFromResource(tex);
        }
        return base.CreateCustomVisuals();
    }

    public override Color NameColor => PurpleColor;
    public override CharacterGender Gender => CharacterGender.Feminine;
    public override int StartingHp => 72;
    public override int StartingGold => 99;

    public override IEnumerable<CardModel> StartingDeck =>
    [
        ModelDb.Card<StrikeWatcher>(),
        ModelDb.Card<StrikeWatcher>(),
        ModelDb.Card<StrikeWatcher>(),
        ModelDb.Card<StrikeWatcher>(),
        ModelDb.Card<DefendWatcher>(),
        ModelDb.Card<DefendWatcher>(),
        ModelDb.Card<DefendWatcher>(),
        ModelDb.Card<DefendWatcher>(),
        ModelDb.Card<Eruption>(),
        ModelDb.Card<Vigilance>(),
    ];

    public override IReadOnlyList<RelicModel> StartingRelics =>
    [
        ModelDb.Relic<PureWater>(),
    ];

    public override CardPoolModel CardPool => ModelDb.CardPool<WatcherCardPool>();
    public override RelicPoolModel RelicPool => ModelDb.RelicPool<WatcherRelicPool>();
    public override PotionPoolModel PotionPool => ModelDb.PotionPool<WatcherPotionPool>();

    public override Control CustomIcon
    {
        get
        {
            var icon = NodeFactory<Control>.CreateFromResource(CustomIconTexturePath);
            icon.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
            return icon;
        }
    }

    public override string CustomIconTexturePath => "character_icon_watcher.png".CharacterUiPath();
    public override string CustomCharacterSelectIconPath => "char_select_watcher.png".CharacterUiPath();
    public override string CustomCharacterSelectLockedIconPath => "char_select_watcher_locked.png".CharacterUiPath();
    public override string CustomMapMarkerPath => "map_marker_watcher.png".CharacterUiPath();

    public override CustomEnergyCounter? CustomEnergyCounter => new(
        layer => $"energy_layer_{layer}.png".CharacterUiPath(),
        outlineColor: new Color("4a1570"),
        burstColor: new Color("c084fc")
    );
}
