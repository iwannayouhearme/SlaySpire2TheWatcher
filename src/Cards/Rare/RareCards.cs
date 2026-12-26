using MegaCrit.Sts2.Core.CardSelection;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.ValueProps;
using WatcherMod.Cards.Tokens;
using WatcherMod.Core;
using WatcherMod.Powers;

namespace WatcherMod.Cards.Rare;

public class Alpha() : WatcherCard(1, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromCard<Beta>()];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        if (CombatState == null) return;
        var beta = CombatState.CreateCard<Beta>(Owner);
        var res = await CardPileCmd.AddGeneratedCardToCombat(beta, PileType.Draw, Owner, CardPilePosition.Random);
        CardCmd.PreviewCardPileAdd(res);
    }

    protected override void OnUpgrade() => AddKeyword(CardKeyword.Innate);
}

public class Blasphemy() : WatcherCard(1, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromPower<DivinityStancePower>()];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        await WatcherStanceCmd.ChangeStance(choiceContext, Owner, WatcherStance.Divinity);
        await PowerCmd.Apply<BlasphemerPower>(choiceContext, Owner.Creature, 1, Owner.Creature, this, false);
    }

    protected override void OnUpgrade() => AddKeyword(CardKeyword.Retain);
}

public class Brilliance() : WatcherCard(1, CardType.Attack, CardRarity.Rare, TargetType.AnyEnemy)
{
    protected override IEnumerable<DynamicVar> CanonicalVars =>
    [
        .. MakeCalculatedDamage(12, (card, _) => WatcherCombatState.Get(card.Owner).TotalMantraGained)
    ];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        ArgumentNullException.ThrowIfNull(cardPlay.Target);
        await DamageCmd.Attack(DynamicVars.CalculatedDamage)
            .FromCard(this, cardPlay)
            .Targeting(cardPlay.Target)
            .WithHitFx("vfx/vfx_heavy_blunt")
            .Execute(choiceContext);
    }

    protected override void OnUpgrade() => DynamicVars.CalculationBase.UpgradeValueBy(4);
}

public class ConjureBlade() : WatcherCard(0, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    protected override bool HasEnergyCostX => true;
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromCard<Expunger>()];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        if (CombatState == null) return;
        int x = ResolveEnergyXValue();
        if (IsUpgraded) x += 1;
        var exp = CombatState.CreateCard<Expunger>(Owner);
        exp.SetHits(x);
        var res = await CardPileCmd.AddGeneratedCardToCombat(exp, PileType.Draw, Owner, CardPilePosition.Random);
        CardCmd.PreviewCardPileAdd(res);
    }
}

public class DeusExMachina() : WatcherCard(-2, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Unplayable, CardKeyword.Exhaust];
    protected override IEnumerable<DynamicVar> CanonicalVars => [new CardsVar(2)];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromCard<Miracle>()];

    public override async Task AfterCardDrawn(PlayerChoiceContext choiceContext, CardModel card, bool fromHandDraw)
    {
        if (card == this && CombatState != null)
        {
            var miracles = new List<CardModel>();
            for (int i = 0; i < DynamicVars.Cards.IntValue; i++)
                miracles.Add(CombatState.CreateCard<Miracle>(Owner));
            await CardCmd.Exhaust(choiceContext, this);
            var res = await CardPileCmd.AddGeneratedCardsToCombat(miracles, PileType.Hand, Owner);
            CardCmd.PreviewCardPileAdd(res);
        }
    }

    protected override void OnUpgrade() => DynamicVars.Cards.UpgradeValueBy(1);
}

public class DevaForm() : WatcherCard(3, CardType.Power, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Ethereal];
    protected override IEnumerable<DynamicVar> CanonicalVars => [new PowerVar<DevaFormPower>(1)];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        await PowerCmd.Apply<DevaFormPower>(choiceContext, Owner.Creature, DynamicVars["DevaFormPower"].IntValue, Owner.Creature, this, false);
    }

    protected override void OnUpgrade() => RemoveKeyword(CardKeyword.Ethereal);
}

public class Devotion() : WatcherCard(1, CardType.Power, CardRarity.Rare, TargetType.Self)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new PowerVar<DevotionPower>(2)];
    protected override IEnumerable<IHoverTip> ExtraHoverTips =>
    [
        HoverTipFactory.FromPower<MantraPower>(),
        HoverTipFactory.FromPower<DivinityStancePower>()
    ];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        await PowerCmd.Apply<DevotionPower>(choiceContext, Owner.Creature, DynamicVars["DevotionPower"].IntValue, Owner.Creature, this, false);
    }

    protected override void OnUpgrade() => DynamicVars["DevotionPower"].UpgradeValueBy(1);
}

public class Establishment() : WatcherCard(1, CardType.Power, CardRarity.Rare, TargetType.Self)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new PowerVar<EstablishmentPower>(1)];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        await PowerCmd.Apply<EstablishmentPower>(choiceContext, Owner.Creature, DynamicVars["EstablishmentPower"].IntValue, Owner.Creature, this, false);
    }

    protected override void OnUpgrade() => AddKeyword(CardKeyword.Innate);
}

public class Judgment() : WatcherCard(1, CardType.Skill, CardRarity.Rare, TargetType.AnyEnemy)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new IntVar("Threshold", 30)];
    protected override bool ShouldGlowGoldInternal => CombatState?.HittableEnemies.Any(e => e.CurrentHp <= DynamicVars["Threshold"].IntValue) == true;

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        ArgumentNullException.ThrowIfNull(cardPlay.Target);
        if (cardPlay.Target.CurrentHp <= DynamicVars["Threshold"].IntValue)
            await CreatureCmd.Kill(cardPlay.Target);
    }

    protected override void OnUpgrade() => DynamicVars["Threshold"].UpgradeValueBy(10);
}

public class LessonLearned() : WatcherCard(2, CardType.Attack, CardRarity.Rare, TargetType.AnyEnemy)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DamageVar(10, ValueProp.Move)];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        ArgumentNullException.ThrowIfNull(cardPlay.Target);
        var cmd = await DamageCmd.Attack(DynamicVars.Damage.BaseValue)
            .FromCard(this, cardPlay)
            .Targeting(cardPlay.Target)
            .WithHitFx("vfx/vfx_heavy_blunt")
            .Execute(choiceContext);
        if (cmd.Results.SelectMany(x => x).Any(r => r.WasTargetKilled))
        {
            var upgradable = Owner.Deck.Cards.Where(c => c.IsUpgradable && !c.IsUpgraded).ToList();
            if (upgradable.Count > 0)
            {
                var rng = Owner.RunState.Rng.CombatCardSelection;
                var chosen = upgradable[rng.NextInt(upgradable.Count)];
                CardCmd.Upgrade(chosen);
                CardCmd.Preview(chosen);
            }
        }
    }

    protected override void OnUpgrade() => DynamicVars.Damage.UpgradeValueBy(3);
}

public class MasterReality() : WatcherCard(1, CardType.Power, CardRarity.Rare, TargetType.Self)
{
    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        await PowerCmd.Apply<MasterRealityPower>(choiceContext, Owner.Creature, 1, Owner.Creature, this, false);
    }

    protected override void OnUpgrade() => EnergyCost.UpgradeBy(-1);
}

public class Omniscience() : WatcherCard(4, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        var draw = Owner.PlayerCombatState?.DrawPile;
        if (draw == null || draw.Cards.Count == 0 || CombatState == null) return;
        var prefs = new CardSelectorPrefs(SelectionScreenPrompt, 1);
        var picked = (await CardSelectCmd.FromCombatPile(choiceContext, draw, Owner, prefs)).FirstOrDefault();
        if (picked == null) return;

        MegaCrit.Sts2.Core.Entities.Creatures.Creature? target = null;
        if (picked.TargetType == TargetType.AnyEnemy)
        {
            var enemies = CombatState.HittableEnemies;
            if (enemies.Count > 0)
                target = enemies[Owner.RunState.Rng.CombatTargets.NextInt(enemies.Count)];
        }

        // Play twice and exhaust cleanly without duplicating cards into discard
        var copy = CombatState.CreateCard(picked.CanonicalInstance, Owner);
        if (picked.IsUpgraded && copy.IsUpgradable && !copy.IsUpgraded)
            CardCmd.Upgrade(copy);
        picked.ExhaustOnNextPlay = true;
        copy.ExhaustOnNextPlay = true;
        await CardCmd.AutoPlay(choiceContext, picked, target, AutoPlayType.Default, skipXCapture: true, skipCardPileVisuals: false);
        if (CombatState.HittableEnemies.Count > 0)
            await CardCmd.AutoPlay(choiceContext, copy, target?.IsAlive == true ? target : CombatState.HittableEnemies.FirstOrDefault(), AutoPlayType.Default, skipXCapture: true, skipCardPileVisuals: false);
        if (picked.Pile != null && picked.Pile.Type != PileType.Exhaust)
            await CardCmd.Exhaust(choiceContext, picked);
    }

    protected override void OnUpgrade() => EnergyCost.UpgradeBy(-1);
}

public class Ragnarok() : WatcherCard(3, CardType.Attack, CardRarity.Rare, TargetType.RandomEnemy)
{
    protected override IEnumerable<DynamicVar> CanonicalVars =>
    [
        new DamageVar(5, ValueProp.Move),
        new RepeatVar(5)
    ];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        if (CombatState == null) return;
        await DamageCmd.Attack(DynamicVars.Damage.BaseValue)
            .WithHitCount(DynamicVars.Repeat.IntValue)
            .FromCard(this, cardPlay)
            .TargetingRandomOpponents(CombatState, allowDuplicates: true)
            .WithHitFx("vfx/vfx_heavy_blunt")
            .Execute(choiceContext);
    }

    protected override void OnUpgrade()
    {
        DynamicVars.Damage.UpgradeValueBy(1);
        DynamicVars.Repeat.UpgradeValueBy(1);
    }
}

public class Scrawl() : WatcherCard(1, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        var hand = Owner.PlayerCombatState?.Hand;
        if (hand == null) return;
        int toDraw = Math.Max(0, CardPile.MaxCardsInHand - hand.Cards.Count);
        if (toDraw > 0)
            await CardPileCmd.Draw(choiceContext, toDraw, Owner, false);
    }

    protected override void OnUpgrade() => EnergyCost.UpgradeBy(-1);
}

public class SpiritShield() : WatcherCard(2, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    protected override IEnumerable<DynamicVar> CanonicalVars =>
    [
        .. MakeCalculatedBlock(0, (card, _) =>
        {
            var hand = card.Owner?.PlayerCombatState?.Hand;
            if (hand == null) return 0;
            return hand.Cards.Count(c => c != card);
        }, mult: 3)
    ];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        await CreatureCmd.GainBlock(Owner.Creature, DynamicVars.CalculatedBlock.Calculate(Owner.Creature), ValueProp.Move, cardPlay);
    }

    protected override void OnUpgrade() => DynamicVars.CalculationExtra.UpgradeValueBy(1);
}

public class Vault() : WatcherCard(3, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        await PowerCmd.Apply<VaultExtraTurnPower>(choiceContext, Owner.Creature, 1, Owner.Creature, this, true);
        WatcherStanceCmd.EndPlayerTurnNow(Owner);
    }

    protected override void OnUpgrade() => EnergyCost.UpgradeBy(-1);
}

public class Wish() : WatcherCard(3, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        if (CombatState == null) return;
        var a = CombatState.CreateCard<BecomeAlmightyOption>(Owner);
        var b = CombatState.CreateCard<FameAndFortuneOption>(Owner);
        var c = CombatState.CreateCard<LiveForeverOption>(Owner);
        if (IsUpgraded)
        {
            CardCmd.Upgrade(a);
            CardCmd.Upgrade(b);
            CardCmd.Upgrade(c);
        }
        var picked = await CardSelectCmd.FromChooseACardScreen(choiceContext, [a, b, c], Owner, canSkip: false);
        if (picked != null)
            await CardCmd.AutoPlay(choiceContext, picked, Owner.Creature, AutoPlayType.Default, skipXCapture: true, skipCardPileVisuals: true);
    }
}
