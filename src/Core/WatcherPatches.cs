using HarmonyLib;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Models;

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
