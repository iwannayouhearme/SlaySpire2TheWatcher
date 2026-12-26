using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.ValueProps;
using WatcherMod.Core;

namespace WatcherMod.Powers;

public class CalmStancePower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Single;

    public override Task AfterApplied(Creature? applier, CardModel? cardSource)
    {
        WatcherStanceVfx.UpdateStanceVfx(Owner, WatcherStance.Calm, playEntryBurst: true);
        return Task.CompletedTask;
    }

    public override Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player)
            WatcherStanceVfx.EnsureStanceVfx(Owner, WatcherStance.Calm);
        return Task.CompletedTask;
    }

    public override Task AfterRemoved(Creature oldOwner)
    {
        if (!oldOwner.HasPower<CalmStancePower>() && !oldOwner.HasPower<WrathStancePower>() && !oldOwner.HasPower<DivinityStancePower>())
            WatcherStanceVfx.UpdateStanceVfx(oldOwner, WatcherStance.None, playEntryBurst: false);
        return Task.CompletedTask;
    }
}

public class WrathStancePower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Single;

    public override Task AfterApplied(Creature? applier, CardModel? cardSource)
    {
        WatcherStanceVfx.UpdateStanceVfx(Owner, WatcherStance.Wrath, playEntryBurst: true);
        return Task.CompletedTask;
    }

    public override Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player)
            WatcherStanceVfx.EnsureStanceVfx(Owner, WatcherStance.Wrath);
        return Task.CompletedTask;
    }

    public override Task AfterRemoved(Creature oldOwner)
    {
        if (!oldOwner.HasPower<CalmStancePower>() && !oldOwner.HasPower<WrathStancePower>() && !oldOwner.HasPower<DivinityStancePower>())
            WatcherStanceVfx.UpdateStanceVfx(oldOwner, WatcherStance.None, playEntryBurst: false);
        return Task.CompletedTask;
    }

    public override decimal ModifyDamageMultiplicative(Creature? target, decimal amount, ValueProp props, Creature? dealer, CardModel? cardSource, CardPlay? cardPlay)
    {
        if (!props.IsPoweredAttack()) return 1m;
        if (dealer == Owner || target == Owner) return 2m;
        return 1m;
    }
}

public class DivinityStancePower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Single;

    public override Task AfterApplied(Creature? applier, CardModel? cardSource)
    {
        WatcherStanceVfx.UpdateStanceVfx(Owner, WatcherStance.Divinity, playEntryBurst: true);
        return Task.CompletedTask;
    }

    public override Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player)
            WatcherStanceVfx.EnsureStanceVfx(Owner, WatcherStance.Divinity);
        return Task.CompletedTask;
    }

    public override Task AfterRemoved(Creature oldOwner)
    {
        if (!oldOwner.HasPower<CalmStancePower>() && !oldOwner.HasPower<WrathStancePower>() && !oldOwner.HasPower<DivinityStancePower>())
            WatcherStanceVfx.UpdateStanceVfx(oldOwner, WatcherStance.None, playEntryBurst: false);
        return Task.CompletedTask;
    }

    public override decimal ModifyDamageMultiplicative(Creature? target, decimal amount, ValueProp props, Creature? dealer, CardModel? cardSource, CardPlay? cardPlay)
    {
        if (!props.IsPoweredAttack()) return 1m;
        if (dealer == Owner) return 3m;
        return 1m;
    }

    public override async Task BeforeSideTurnStart(PlayerChoiceContext choiceContext, CombatSide side, IReadOnlyList<Creature> participants, ICombatState combatState)
    {
        if (side == Owner.Side && Owner.Player != null)
            await WatcherStanceCmd.ChangeStance(choiceContext, Owner.Player, WatcherStance.None);
    }
}

public class MantraPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;
}
