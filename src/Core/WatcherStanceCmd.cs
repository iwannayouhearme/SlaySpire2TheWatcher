using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using WatcherMod.Powers;
using WatcherMod.Relics;

namespace WatcherMod.Core;

public static class WatcherStanceCmd
{
    public static WatcherStance GetStance(Player player)
    {
        var c = player.Creature;
        if (c.HasPower<DivinityStancePower>()) return WatcherStance.Divinity;
        if (c.HasPower<WrathStancePower>()) return WatcherStance.Wrath;
        if (c.HasPower<CalmStancePower>()) return WatcherStance.Calm;
        return WatcherStance.None;
    }

    public static bool IsInStance(Player player, WatcherStance stance) => GetStance(player) == stance;

    public static async Task ChangeStance(PlayerChoiceContext ctx, Player player, WatcherStance target)
    {
        var oldStance = GetStance(player);
        if (oldStance == target) return;

        var c = player.Creature;
        // Remove previous stance power
        var calm = c.GetPower<CalmStancePower>();
        if (calm != null) await PowerCmd.Remove(calm);
        var wrath = c.GetPower<WrathStancePower>();
        if (wrath != null) await PowerCmd.Remove(wrath);
        var divinity = c.GetPower<DivinityStancePower>();
        if (divinity != null) await PowerCmd.Remove(divinity);

        // Exiting Calm grants 2 Energy (+1 with Violet Lotus)
        if (oldStance == WatcherStance.Calm)
        {
            int energy = 2;
            if (player.Relics.Any(r => r is VioletLotus)) energy += 1;
            await PlayerCmd.GainEnergy(energy, player);
        }

        // Apply new stance power
        switch (target)
        {
            case WatcherStance.Calm:
                await PowerCmd.Apply<CalmStancePower>(ctx, c, 1, c, null, true);
                break;
            case WatcherStance.Wrath:
                await PowerCmd.Apply<WrathStancePower>(ctx, c, 1, c, null, true);
                break;
            case WatcherStance.Divinity:
                await PowerCmd.Apply<DivinityStancePower>(ctx, c, 1, c, null, true);
                await PlayerCmd.GainEnergy(3, player);
                break;
        }

        // Dispatch stance change event to all powers, relics, and cards in combat piles
        var listeners = new List<IWatcherStanceListener>();
        foreach (var p in c.Powers.ToList())
            if (p is IWatcherStanceListener l) listeners.Add(l);
        foreach (var r in player.Relics.ToList())
            if (r is IWatcherStanceListener l) listeners.Add(l);
        var pcs = player.PlayerCombatState;
        if (pcs != null)
        {
            foreach (var card in pcs.AllCards.ToList())
                if (card is IWatcherStanceListener l) listeners.Add(l);
        }

        foreach (var listener in listeners)
            await listener.AfterStanceChanged(ctx, player, oldStance, target);
    }

    public static async Task GainMantra(PlayerChoiceContext ctx, Player player, int amount, CardModel? cardSource = null)
    {
        if (amount <= 0) return;
        var c = player.Creature;
        WatcherCombatState.Get(player).TotalMantraGained += amount;
        await PowerCmd.Apply<MantraPower>(ctx, c, amount, c, cardSource, false);

        var mantra = c.GetPower<MantraPower>();
        while (mantra != null && mantra.Amount >= 10)
        {
            await PowerCmd.ModifyAmount(ctx, mantra, -10, c, null, true);
            await ChangeStance(ctx, player, WatcherStance.Divinity);
            mantra = c.GetPower<MantraPower>();
        }
    }

    public static bool LastCardWas(Player player, CardType type)
        => WatcherCombatState.Get(player).LastPlayedCardType == type;

    public static void EndPlayerTurnNow(Player player)
    {
        PlayerCmd.EndTurn(player, false, null);
    }
}
