using BaseLib.Abstracts;
using BaseLib.Commands;
using BaseLib.Extensions;
using BaseLib.Hooks;
using BaseLib.Utils;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Relics;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.Runs;
using MegaCrit.Sts2.Core.ValueProps;
using WatcherMod.Cards.Tokens;
using WatcherMod.Character;
using WatcherMod.Core;
using WatcherMod.Extensions;

namespace WatcherMod.Relics;

[Pool(typeof(WatcherRelicPool))]
public abstract class WatcherRelic : CustomRelicModel
{
    public override string PackedIconPath => $"{Id.Entry.RemovePrefix().ToLowerInvariant()}.png".RelicImagePath();
    protected override string PackedIconOutlinePath => $"{Id.Entry.RemovePrefix().ToLowerInvariant()}_outline.png".RelicImagePath();
    protected override string BigIconPath => $"{Id.Entry.RemovePrefix().ToLowerInvariant()}.png".BigRelicImagePath();
}

public class PureWater : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Starter;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner && Owner.Creature.CombatState?.RoundNumber == 1)
        {
            Flash();
            var miracle = Owner.Creature.CombatState.CreateCard<Miracle>(Owner);
            var res = await CardPileCmd.AddGeneratedCardToCombat(miracle, PileType.Hand, Owner);
            CardCmd.PreviewCardPileAdd(res);
        }
    }
}

public class HolyWater : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Ancient;

    public override bool IsAllowed(IRunState runState)
    {
        return runState.Players.Any(p => p.Relics.Any(r => r is PureWater));
    }

    public override async Task AfterObtained()
    {
        var pure = Owner.Relics.FirstOrDefault(r => r is PureWater);
        if (pure != null)
            await RelicCmd.Remove(pure);
    }

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner && Owner.Creature.CombatState?.RoundNumber == 1)
        {
            Flash();
            var miracles = new List<CardModel>();
            for (int i = 0; i < 3; i++)
                miracles.Add(Owner.Creature.CombatState.CreateCard<Miracle>(Owner));
            var res = await CardPileCmd.AddGeneratedCardsToCombat(miracles, PileType.Hand, Owner);
            CardCmd.PreviewCardPileAdd(res);
        }
    }
}

public class Damaru : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Common;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner)
        {
            Flash();
            await WatcherStanceCmd.GainMantra(choiceContext, player, 1, null);
        }
    }
}

public class Duality : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Uncommon;

    public override async Task AfterCardPlayed(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        if (cardPlay.Card.Owner == Owner && cardPlay.Card.Type == CardType.Attack)
        {
            Flash();
            await PowerCmd.Apply<TemporaryDexterityPower>(choiceContext, Owner.Creature, 1, Owner.Creature, null, false);
        }
    }
}

public class TeardropLocket : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Uncommon;

    public override async Task AfterPlayerTurnStart(PlayerChoiceContext choiceContext, Player player)
    {
        if (player == Owner && Owner.Creature.CombatState?.RoundNumber == 1)
        {
            Flash();
            await WatcherStanceCmd.ChangeStance(choiceContext, player, WatcherStance.Calm);
        }
    }
}

public class CloakClasp : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Rare;

    public override async Task BeforeSideTurnEnd(PlayerChoiceContext choiceContext, CombatSide side, IEnumerable<Creature> participants)
    {
        if (side == Owner.Creature.Side && Owner.PlayerCombatState != null)
        {
            int count = Owner.PlayerCombatState.Hand.Cards.Count;
            if (count > 0)
            {
                Flash();
                await CreatureCmd.GainBlock(Owner.Creature, count, ValueProp.Unpowered, null);
            }
        }
    }
}

public class GoldenEye : WatcherRelic, IModifyScryAmount
{
    public override RelicRarity Rarity => RelicRarity.Rare;

    public int ModifyScryAmount(Player player, int amount)
    {
        return player == Owner ? amount + 2 : amount;
    }

    public Task AfterModifyingScryAmount(PlayerChoiceContext ctx, Player player, int originalAmount, int modifiedAmount)
    {
        if (player == Owner) Flash();
        return Task.CompletedTask;
    }
}

public class VioletLotus : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Ancient;
}

public class Melange : WatcherRelic
{
    public override RelicRarity Rarity => RelicRarity.Shop;

    public override async Task AfterShuffle(PlayerChoiceContext choiceContext, Player shuffler)
    {
        if (shuffler == Owner)
        {
            Flash();
            await ScryCmd.Execute(choiceContext, Owner, 3);
        }
    }
}
