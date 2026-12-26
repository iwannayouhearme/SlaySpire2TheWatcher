using Godot;
using HarmonyLib;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Nodes.Screens.CharacterSelect;
using WatcherMod.Character;
using WatcherMod.Extensions;

namespace WatcherMod.Core;

[HarmonyPatch(typeof(CardModel), nameof(CardModel.OnPlayWrapper))]
public static class WatcherLastCardPlayedPatch
{
    [HarmonyPostfix]
    public static void TrackLastCard(CardModel __instance, ref Task __result)
    {
        if (__instance.Owner?.Creature.CombatState == null) return;
        var type = __instance.Type;
        var owner = __instance.Owner;
        if (type is CardType.Attack or CardType.Skill or CardType.Power)
            __result = TrackAfterAsync(__result, owner, type);
    }

    private static async Task TrackAfterAsync(Task original, Player owner, CardType type)
    {
        await original;
        if (owner.Creature.CombatState != null)
            WatcherCombatState.Get(owner).LastPlayedCardType = type;
    }
}

[HarmonyPatch(typeof(NCharacterSelectScreen), nameof(NCharacterSelectScreen.SelectCharacter))]
public static class WatcherCharSelectBgPatch
{
    private const string BgNodeName = "WatcherSelectBg";

    [HarmonyPostfix]
    public static void UpdateSelectBackground(NCharacterSelectScreen __instance, CharacterModel characterModel)
    {
        var bgContainer = __instance._bgContainer;
        if (bgContainer == null) return;

        var existing = bgContainer.GetNodeOrNull<Node>(BgNodeName);
        if (existing != null)
        {
            bgContainer.RemoveChild(existing);
            existing.QueueFree();
        }

        if (characterModel is WatcherCharacter)
        {
            foreach (var child in bgContainer.GetChildren())
            {
                if (child is CanvasItem ci) ci.Visible = false;
            }

            var bgPath = "char_select_bg_watcher.png".CharacterUiPath();
            var tex = ResourceLoader.Exists(bgPath) ? ResourceLoader.Load<Texture2D>(bgPath) : null;
            if (tex != null)
            {
                var rect = new TextureRect
                {
                    Name = BgNodeName,
                    Texture = tex,
                    ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
                    StretchMode = TextureRect.StretchModeEnum.KeepAspectCovered,
                    MouseFilter = Control.MouseFilterEnum.Ignore
                };
                bgContainer.AddChild(rect);
                rect.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
            }
        }
        else
        {
            foreach (var child in bgContainer.GetChildren())
            {
                if (child is CanvasItem ci) ci.Visible = true;
            }
        }
    }
}
