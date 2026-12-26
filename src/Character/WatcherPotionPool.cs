using BaseLib.Abstracts;
using Godot;
using WatcherMod.Extensions;

namespace WatcherMod.Character;

public class WatcherPotionPool : CustomPotionPoolModel
{
    public override Color LabOutlineColor => WatcherCharacter.PurpleColor;
    public override string BigEnergyIconPath => "big_energy.png".CharacterUiPath();
    public override string TextEnergyIconPath => "text_energy.png".CharacterUiPath();
}
