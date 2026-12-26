using BaseLib.Abstracts;
using BaseLib.Extensions;
using BaseLib.Utils;
using MegaCrit.Sts2.Core.Entities.Cards;
using WatcherMod.Character;
using WatcherMod.Extensions;

namespace WatcherMod.Cards;

[Pool(typeof(WatcherCardPool))]
public abstract class WatcherCard(int cost, CardType type, CardRarity rarity, TargetType target, bool showInLibrary = true)
    : CustomCardModel(cost, type, rarity, target, showInLibrary)
{
    protected override string PortraitPngPath => $"{Id.Entry.RemovePrefix().ToLowerInvariant()}.png".BigCardImagePath();
    public override string PortraitPath => $"{Id.Entry.RemovePrefix().ToLowerInvariant()}.png".CardImagePath();
}

[Pool(typeof(WatcherCardPool))]
public abstract class WatcherTokenCard(int cost, CardType type, TargetType target)
    : WatcherCard(cost, type, CardRarity.Token, target, true)
{
    public override bool CanBeGeneratedInCombat => false;
}

[Pool(typeof(WatcherCardPool))]
public abstract class WatcherOptionCard(CardType type, TargetType target)
    : WatcherCard(-2, type, CardRarity.Token, target, false)
{
    public override bool CanBeGeneratedInCombat => false;
}
