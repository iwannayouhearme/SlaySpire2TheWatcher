using System.Reflection;
using BaseLib.Utils.NodeFactories;
using Godot;
using HarmonyLib;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Multiplayer.Game.Lobby;
using MegaCrit.Sts2.Core.Nodes.RestSite;
using MegaCrit.Sts2.Core.Nodes.Rooms;
using MegaCrit.Sts2.Core.Nodes.Screens.CharacterSelect;
using MegaCrit.Sts2.Core.Nodes.Screens.Shops;
using WatcherMod.Character;
using WatcherMod.Extensions;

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

[HarmonyPatch(typeof(NCharacterSelectScreen), nameof(NCharacterSelectScreen.SelectCharacter))]
public static class WatcherCharSelectBgPatch
{
    private const string BgNodeName = "WatcherSelectBg";

    [HarmonyPostfix]
    public static void UpdateSelectBackground(NCharacterSelectScreen __instance, CharacterModel characterModel)
    {
        ApplyBackground(__instance._bgContainer, characterModel is WatcherCharacter);
    }

    public static void ApplyBackground(Control? bgContainer, bool isWatcher)
    {
        if (bgContainer == null) return;

        var existing = bgContainer.GetNodeOrNull<Node>(BgNodeName);
        if (existing != null)
        {
            bgContainer.RemoveChild(existing);
            existing.QueueFree();
        }

        if (isWatcher)
        {
            foreach (var child in bgContainer.GetChildren())
            {
                if (child is CanvasItem ci) ci.Visible = false;
            }

            var bgPath = "char_select_bg_watcher.png".CharacterUiPath();
            var tex = ResourceLoader.Exists(bgPath) ? ResourceLoader.Load<Texture2D>(bgPath) : null;
            if (tex != null)
            {
                var rect = new TextureRect
                {
                    Name = BgNodeName,
                    Texture = tex,
                    ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
                    StretchMode = TextureRect.StretchModeEnum.KeepAspectCovered,
                    MouseFilter = Control.MouseFilterEnum.Ignore
                };
                bgContainer.AddChild(rect);
                rect.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
            }
        }
        else
        {
            foreach (var child in bgContainer.GetChildren())
            {
                if (child is CanvasItem ci) ci.Visible = true;
            }
        }
    }
}

[HarmonyPatch(typeof(NMultiplayerLoadGameScreen), "AfterMultiplayerStarted")]
public static class WatcherMultiplayerLoadBgPatch
{
    private static readonly FieldInfo? LobbyField = typeof(NMultiplayerLoadGameScreen)
        .GetFields(BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public)
        .FirstOrDefault(f => f.FieldType == typeof(LoadRunLobby));

    [HarmonyPostfix]
    public static void UpdateLoadGameBackground(NMultiplayerLoadGameScreen __instance)
    {
        try
        {
            if (LobbyField?.GetValue(__instance) is not LoadRunLobby lobby) return;
            var localNetId = lobby.NetService?.NetId;
            var players = lobby.Run?.Players;
            if (players == null) return;

            var localPlayer = players.FirstOrDefault(p => p.NetId == localNetId);
            if (localPlayer == null) return;

            var watcherId = ModelDb.Character<WatcherCharacter>().Id;
            bool isWatcher = localPlayer.CharacterId == watcherId;
            WatcherCharSelectBgPatch.ApplyBackground(__instance._bgContainer, isWatcher);
        }
        catch (Exception ex)
        {
            MainFile.Logger.Warn($"Failed to update multiplayer load game background: {ex.Message}");
        }
    }
}

[HarmonyPatch(typeof(NRestSiteCharacter), nameof(NRestSiteCharacter.Create))]
public static class WatcherRestSiteVisualPatch
{
    private static readonly FieldInfo? CharIndexField = AccessTools.Field(typeof(NRestSiteCharacter), "_characterIndex");

    [HarmonyPrefix]
    public static bool UseWatcherRestSiteVisual(Player player, int characterIndex, ref NRestSiteCharacter? __result)
    {
        if (player.Character is not WatcherCharacter) return true;

        try
        {
            var path = "watcher_combat.png".CharacterUiPath();
            var tex = ResourceLoader.Exists(path) ? ResourceLoader.Load<Texture2D>(path) : null;
            if (tex == null) return true;

            var node = NodeFactory<NRestSiteCharacter>.CreateFromResource(tex);
            node.Player = player;
            CharIndexField?.SetValue(node, characterIndex);
            node.Scale = new Vector2(0.85f, 0.85f);
            __result = node;
            return false;
        }
        catch (Exception ex)
        {
            MainFile.Logger.Warn($"Failed to create Watcher rest site visual: {ex.Message}");
            return true;
        }
    }
}

[HarmonyPatch(typeof(NMerchantRoom), nameof(NMerchantRoom._Ready))]
public static class WatcherMerchantVisualPatch
{
    private static readonly FieldInfo? PlayersField = typeof(NMerchantRoom)
        .GetFields(BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public)
        .FirstOrDefault(f => typeof(IReadOnlyList<Player>).IsAssignableFrom(f.FieldType));

    private static readonly FieldInfo? PlayerVisualsField = typeof(NMerchantRoom)
        .GetFields(BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public)
        .FirstOrDefault(f => f.FieldType == typeof(List<NMerchantCharacter>));

    [HarmonyPostfix]
    public static void ReplaceWatcherMerchantVisual(NMerchantRoom __instance)
    {
        try
        {
            if (PlayersField?.GetValue(__instance) is not IReadOnlyList<Player> players) return;
            var visualsList = PlayerVisualsField?.GetValue(__instance) as List<NMerchantCharacter>;
            var visualsRo = __instance.PlayerVisuals;
            if (visualsRo == null) return;

            var path = "watcher_combat.png".CharacterUiPath();
            var tex = ResourceLoader.Exists(path) ? ResourceLoader.Load<Texture2D>(path) : null;
            if (tex == null) return;

            int count = Math.Min(players.Count, visualsRo.Count);
            for (int i = 0; i < count; i++)
            {
                if (players[i].Character is not WatcherCharacter) continue;
                var oldNode = visualsRo[i];
                if (oldNode == null) continue;
                var parent = oldNode.GetParent();
                if (parent == null) continue;

                var replacement = NodeFactory<NMerchantCharacter>.CreateFromResource(tex);
                replacement.Name = oldNode.Name;
                replacement.Position = oldNode.Position;
                replacement.Scale = oldNode.Scale * 0.9f;
                replacement.ZIndex = oldNode.ZIndex;

                int idx = oldNode.GetIndex();
                parent.RemoveChild(oldNode);
                parent.AddChild(replacement);
                parent.MoveChild(replacement, idx);
                oldNode.QueueFree();

                if (visualsList != null && i < visualsList.Count)
                    visualsList[i] = replacement;
            }
        }
        catch (Exception ex)
        {
            MainFile.Logger.Warn($"Failed to replace Watcher merchant visual: {ex.Message}");
        }
    }
}
