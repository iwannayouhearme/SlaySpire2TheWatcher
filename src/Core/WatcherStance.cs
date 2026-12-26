using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;

namespace WatcherMod.Core;

public enum WatcherStance
{
    None = 0,
    Calm = 1,
    Wrath = 2,
    Divinity = 3
}

public interface IWatcherStanceListener
{
    Task AfterStanceChanged(PlayerChoiceContext ctx, Player player, WatcherStance oldStance, WatcherStance newStance);
}
