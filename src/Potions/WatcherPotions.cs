using BaseLib.Abstracts;
using BaseLib.Extensions;
using BaseLib.Utils;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Potions;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using WatcherMod.Cards.Tokens;
using WatcherMod.Character;
using WatcherMod.Core;
using WatcherMod.Extensions;

namespace WatcherMod.Potions;

[Pool(typeof(WatcherPotionPool))]
public abstract class WatcherPotion : CustomPotionModel
{
    public override string? CustomPackedImagePath => $"{Id.Entry.RemovePrefix().ToLowerInvariant()}.png".PotionImagePath();
    public override string? CustomPackedOutlinePath => $"{Id.Entry.RemovePrefix().ToLowerInvariant()}.png".PotionOutlineImagePath();
}

public class BottledMiracle : WatcherPotion
{
    public override PotionRarity Rarity => PotionRarity.Common;
    public override PotionUsage Usage => PotionUsage.CombatOnly;
    public override TargetType TargetType => TargetType.Self;

    protected override async Task OnUse(PlayerChoiceContext choiceContext, Creature? target)
    {
        if (Owner.Creature.CombatState == null) return;
        int count = 2;
        var list = new List<CardModel>();
        for (int i = 0; i < count; i++)
            list.Add(Owner.Creature.CombatState.CreateCard<Miracle>(Owner));
        var res = await CardPileCmd.AddGeneratedCardsToCombat(list, PileType.Hand, Owner);
        CardCmd.PreviewCardPileAdd(res);
    }
}

public class StancePotion : WatcherPotion
{
    public override PotionRarity Rarity => PotionRarity.Uncommon;
    public override PotionUsage Usage => PotionUsage.CombatOnly;
    public override TargetType TargetType => TargetType.Self;

    protected override async Task OnUse(PlayerChoiceContext choiceContext, Creature? target)
    {
        if (Owner.Creature.CombatState == null) return;
        var options = new List<CardModel>
        {
            Owner.Creature.CombatState.CreateCard<ChooseCalmOption>(Owner),
            Owner.Creature.CombatState.CreateCard<ChooseWrathOption>(Owner)
        };
        var picked = await CardSelectCmd.FromChooseACardScreen(choiceContext, options, Owner, canSkip: false);
        if (picked is ChooseCalmOption)
            await WatcherStanceCmd.ChangeStance(choiceContext, Owner, WatcherStance.Calm);
        else if (picked is ChooseWrathOption)
            await WatcherStanceCmd.ChangeStance(choiceContext, Owner, WatcherStance.Wrath);
    }
}

public class Ambrosia : WatcherPotion
{
    public override PotionRarity Rarity => PotionRarity.Rare;
    public override PotionUsage Usage => PotionUsage.CombatOnly;
    public override TargetType TargetType => TargetType.Self;

    protected override async Task OnUse(PlayerChoiceContext choiceContext, Creature? target)
    {
        await WatcherStanceCmd.ChangeStance(choiceContext, Owner, WatcherStance.Divinity);
    }
}
