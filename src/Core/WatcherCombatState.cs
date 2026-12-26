using System.Runtime.CompilerServices;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;

namespace WatcherMod.Core;

public sealed class WatcherPlayerCombatData
{
    public int TotalMantraGained { get; set; }
    public CardType? LastPlayedCardType { get; set; }
    public bool ExtraTurnQueued { get; set; }
}

public sealed class WatcherCombatTracker
{
    private readonly Dictionary<Player, WatcherPlayerCombatData> _players = new();

    public WatcherPlayerCombatData GetPlayer(Player player)
    {
        if (!_players.TryGetValue(player, out var data))
        {
            data = new WatcherPlayerCombatData();
            _players[player] = data;
        }
        return data;
    }
}

public static class WatcherCombatState
{
    private static readonly ConditionalWeakTable<ICombatState, WatcherCombatTracker> Table = new();

    public static WatcherPlayerCombatData Get(Player player)
    {
        var combat = player.Creature.CombatState;
        if (combat == null) return new WatcherPlayerCombatData();
        return Table.GetValue(combat, _ => new WatcherCombatTracker()).GetPlayer(player);
    }

    public static bool HasTracker(ICombatState? combat) => combat != null && Table.TryGetValue(combat, out _);
}
