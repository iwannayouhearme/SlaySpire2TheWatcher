using BaseLib.Abstracts;
using Godot;
using WatcherMod.Extensions;

namespace WatcherMod.Character;

public class WatcherCardPool : CustomCardPoolModel
{
    public override string Title => "watcher";

    public override string BigEnergyIconPath => "big_energy.png".CharacterUiPath();
    public override string TextEnergyIconPath => "text_energy.png".CharacterUiPath();

    // Royal purple tint matching StS1 Watcher
    public override float H => 0.78f;
    public override float S => 0.68f;
    public override float V => 0.85f;

    public override Color DeckEntryCardColor => WatcherCharacter.PurpleColor;
    public override bool IsColorless => false;
}
