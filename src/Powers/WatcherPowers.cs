using BaseLib.Commands;
using BaseLib.Hooks;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;
using WatcherMod.Cards.Tokens;
using WatcherMod.Core;

namespace WatcherMod.Powers;

public class MarkPower : WatcherPower
{
    public override PowerType Type => PowerType.Debuff;
    public override PowerStackType StackType => PowerStackType.Counter;
}

public class MentalFortressPower : WatcherPower, IWatcherStanceListener
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public async Task AfterStanceChanged(PlayerChoiceContext ctx, Player player, WatcherStance oldStance, WatcherStance newStance)
    {
        if (player == Owner.Player && Amount > 0)
        {
            Flash();
            await CreatureCmd.GainBlock(Owner, Amount, ValueProp.Unpowered, null);
        }
    }
}

public class RushdownPower : WatcherPower, IWatcherStanceListener
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public async Task AfterStanceChanged(PlayerChoiceContext ctx, Player player, WatcherStance oldStance, WatcherStance newStance)
    {
        if (player == Owner.Player && newStance == WatcherStance.Wrath && Amount > 0)
        {
            Flash();
            await CardPileCmd.Draw(ctx, Amount, player, false);
        }
    }
}

public class LikeWaterPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task BeforeSideTurnEnd(PlayerChoiceContext choiceContext, CombatSide side, IEnumerable<Creature> participants)
    {
        if (side == Owner.Side && Owner.Player != null && WatcherStanceCmd.IsInStance(Owner.Player, WatcherStance.Calm) && Amount > 0)
        {
            Flash();
            await CreatureCmd.GainBlock(Owner, Amount, ValueProp.Unpowered, null);
        }
    }
}

public class ForesightPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player && Amount > 0)
        {
            Flash();
            await ScryCmd.Execute(choiceContext, player, Amount);
        }
    }
}

public class NirvanaPower : WatcherPower, IAfterScryed
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public async Task AfterScryed(PlayerChoiceContext ctx, Player player, int scryAmount, int discardAmount, List<CardModel> seen, List<CardModel> discarded)
    {
        if (player == Owner.Player && Amount > 0)
        {
            Flash();
            await CreatureCmd.GainBlock(Owner, Amount, ValueProp.Unpowered, null);
        }
    }
}

public class BattleHymnPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player && Owner.CombatState != null && Amount > 0)
        {
            Flash();
            var cards = new List<CardModel>();
            for (int i = 0; i < Amount; i++)
                cards.Add(Owner.CombatState.CreateCard<Smite>(player));
            var results = await CardPileCmd.AddGeneratedCardsToCombat(cards, PileType.Hand, player);
            CardCmd.PreviewCardPileAdd(results);
        }
    }
}

public class StudyPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task BeforeSideTurnEnd(PlayerChoiceContext choiceContext, CombatSide side, IEnumerable<Creature> participants)
    {
        if (side == Owner.Side && Owner.Player != null && Owner.CombatState != null && Amount > 0)
        {
            Flash();
            var cards = new List<CardModel>();
            for (int i = 0; i < Amount; i++)
                cards.Add(Owner.CombatState.CreateCard<Insight>(Owner.Player));
            var results = await CardPileCmd.AddGeneratedCardsToCombat(cards, PileType.Draw, Owner.Player, CardPilePosition.Random);
            CardCmd.PreviewCardPileAdd(results);
        }
    }
}

public class DevotionPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player && Amount > 0)
        {
            Flash();
            await WatcherStanceCmd.GainMantra(choiceContext, player, Amount, null);
        }
    }
}

public class DevaFormPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    private int _energyGain = 1;

    protected override void DeepCloneFields()
    {
        base.DeepCloneFields();
    }

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player && Amount > 0)
        {
            Flash();
            await PlayerCmd.GainEnergy(_energyGain, player);
            _energyGain += Amount;
        }
    }
}

public class EstablishmentPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override Task AfterFlush(PlayerChoiceContext choiceContext, Player player, IReadOnlyCollection<CardModel> flushedCards, IReadOnlyCollection<CardModel> retainedCards)
    {
        if (player == Owner.Player && Amount > 0 && retainedCards.Count > 0)
        {
            Flash();
            foreach (var card in retainedCards)
            {
                if (!card.EnergyCost.CostsX)
                    card.EnergyCost.AddThisCombat(-Amount, reduceOnly: true);
            }
        }
        return Task.CompletedTask;
    }
}

public class MasterRealityPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Single;

    public override Task AfterCardGeneratedForCombat(CardModel card, Player? creator)
    {
        if (creator == Owner.Player && card.IsUpgradable && !card.IsUpgraded)
        {
            Flash();
            CardCmd.Upgrade(card);
        }
        return Task.CompletedTask;
    }
}

public class OmegaPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task BeforeSideTurnEnd(PlayerChoiceContext choiceContext, CombatSide side, IEnumerable<Creature> participants)
    {
        if (side == Owner.Side && Owner.CombatState != null && Amount > 0)
        {
            Flash();
            var targets = Owner.CombatState.HittableEnemies.ToList();
            if (targets.Count > 0)
                await CreatureCmd.Damage(choiceContext, targets, Amount, ValueProp.Unpowered, Owner);
        }
    }
}

public class FastingEnergyDownPower : WatcherPower
{
    public override PowerType Type => PowerType.Debuff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override decimal ModifyMaxEnergy(Player player, decimal amount)
    {
        if (player == Owner.Player)
            return Math.Max(0m, amount - Amount);
        return amount;
    }
}

public class CollectMiraclePower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player && Owner.CombatState != null && Amount > 0)
        {
            Flash();
            var miracle = Owner.CombatState.CreateCard<Miracle>(player);
            CardCmd.Upgrade(miracle);
            var res = await CardPileCmd.AddGeneratedCardToCombat(miracle, PileType.Hand, player);
            CardCmd.PreviewCardPileAdd(res);
            await PowerCmd.Decrement(this);
        }
    }
}

public class SimmeringFuryPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player && Amount > 0)
        {
            Flash();
            int draw = Amount;
            await PowerCmd.Remove(this);
            await WatcherStanceCmd.ChangeStance(choiceContext, player, WatcherStance.Wrath);
            await CardPileCmd.Draw(choiceContext, draw, player, false);
        }
    }
}

public class SwivelFreeAttackPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override bool TryModifyEnergyCostInCombat(CardModel card, decimal originalCost, out decimal modifiedCost)
    {
        if (card.Owner == Owner.Player && card.Type == CardType.Attack && !card.EnergyCost.CostsX && Amount > 0)
        {
            modifiedCost = 0m;
            return true;
        }
        modifiedCost = originalCost;
        return false;
    }

    public override async Task AfterCardPlayed(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        if (cardPlay.Card.Owner == Owner.Player && cardPlay.Card.Type == CardType.Attack)
        {
            Flash();
            await PowerCmd.Decrement(this);
        }
    }
}

public class TalkToTheHandPower : WatcherPower
{
    public override PowerType Type => PowerType.Debuff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task AfterDamageReceived(PlayerChoiceContext choiceContext, Creature target, DamageResult result, ValueProp props, Creature? dealer, CardModel? cardSource)
    {
        if (target == Owner && props.IsPoweredAttack() && dealer != null && dealer.IsAlive && Amount > 0)
        {
            Flash();
            await CreatureCmd.GainBlock(dealer, Amount, ValueProp.Unpowered, null);
        }
    }
}

public class WaveOfTheHandPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override async Task AfterBlockGained(Creature creature, decimal amount, ValueProp props, CardModel? cardSource)
    {
        if (creature == Owner && amount > 0 && Owner.CombatState != null && Amount > 0)
        {
            Flash();
            var targets = Owner.CombatState.HittableEnemies.ToList();
            if (targets.Count > 0)
                await PowerCmd.Apply<WeakPower>(new ThrowingPlayerChoiceContext(), targets, Amount, Owner, null, false);
        }
    }

    public override async Task AfterSideTurnEnd(PlayerChoiceContext choiceContext, CombatSide side, IEnumerable<Creature> participants)
    {
        if (side == Owner.Side)
            await PowerCmd.Remove(this);
    }
}

public class BlasphemerPower : WatcherPower
{
    public override PowerType Type => PowerType.Debuff;
    public override PowerStackType StackType => PowerStackType.Single;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner.Player)
        {
            Flash();
            await PowerCmd.Remove(this);
            await CreatureCmd.Damage(choiceContext, Owner, 99999m, ValueProp.Unblockable | ValueProp.Unpowered, Owner);
        }
    }
}

public class VaultExtraTurnPower : WatcherPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Single;

    public override bool ShouldTakeExtraTurn(Player player) => player == Owner.Player;

    public override async Task AfterTakingExtraTurn(Player player)
    {
        if (player == Owner.Player)
            await PowerCmd.Remove(this);
    }
}
