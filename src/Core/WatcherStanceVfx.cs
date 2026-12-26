using Godot;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Nodes.Rooms;
using WatcherMod.Extensions;

namespace WatcherMod.Core;

public static class WatcherStanceVfx
{
    private const string AuraNodeName = "WatcherStanceAura";

    public static void EnsureStanceVfx(Creature? creature, WatcherStance stance)
    {
        if (creature == null || stance == WatcherStance.None) return;
        var room = NCombatRoom.Instance;
        if (room == null) return;
        var visuals = room.GetCreatureNode(creature)?.Visuals;
        if (visuals == null) return;
        if (visuals.GetNodeOrNull<Node>(AuraNodeName) == null)
            UpdateStanceVfx(creature, stance, playEntryBurst: false);
    }

    public static void UpdateStanceVfx(Creature? creature, WatcherStance stance, bool playEntryBurst = true)
    {
        if (creature == null) return;
        var room = NCombatRoom.Instance;
        if (room == null) return;

        var creatureNode = room.GetCreatureNode(creature);
        var visuals = creatureNode?.Visuals;
        if (visuals == null) return;

        // Clear any existing stance aura
        var existing = visuals.GetNodeOrNull<Node>(AuraNodeName);
        if (existing != null)
        {
            visuals.RemoveChild(existing);
            existing.QueueFree();
        }

        // Reset body tint
        if (visuals.Body != null)
            visuals.Body.Modulate = Colors.White;

        if (stance == WatcherStance.None)
            return;

        // Configure per-stance palette & particle dynamics
        Color auraColor;
        Color bodyTint;
        Color burstColor;
        string particleFile;
        int amount;
        float velMin, velMax, gravityY, scaleMin, scaleMax, lifetime, auraBaseAlpha, auraScale;
        Gradient ramp;

        switch (stance)
        {
            case WatcherStance.Calm:
                auraColor = new Color("38bdf8");
                bodyTint = new Color(0.84f, 0.96f, 1.0f);
                burstColor = new Color("7dd3fc");
                particleFile = "stance_particle_soft.png";
                amount = 28;
                velMin = 20f;
                velMax = 55f;
                gravityY = -35f;
                scaleMin = 0.45f;
                scaleMax = 1.05f;
                lifetime = 1.35f;
                auraBaseAlpha = 0.48f;
                auraScale = 1.45f;
                ramp = MakeGradient(
                    (0.0f, new Color(0.88f, 0.98f, 1.0f, 0.0f)),
                    (0.2f, new Color(0.35f, 0.80f, 1.0f, 0.78f)),
                    (0.7f, new Color(0.22f, 0.60f, 0.98f, 0.48f)),
                    (1.0f, new Color(0.15f, 0.45f, 0.92f, 0.0f))
                );
                break;

            case WatcherStance.Wrath:
                auraColor = new Color("ff3b30");
                bodyTint = new Color(1.0f, 0.72f, 0.68f);
                burstColor = new Color("ff6b35");
                particleFile = "stance_particle_flame.png";
                amount = 44;
                velMin = 55f;
                velMax = 140f;
                gravityY = -120f;
                scaleMin = 0.55f;
                scaleMax = 1.3f;
                lifetime = 0.85f;
                auraBaseAlpha = 0.56f;
                auraScale = 1.55f;
                ramp = MakeGradient(
                    (0.0f, new Color(1.0f, 0.90f, 0.40f, 0.0f)),
                    (0.15f, new Color(1.0f, 0.86f, 0.35f, 0.92f)),
                    (0.55f, new Color(1.0f, 0.42f, 0.10f, 0.78f)),
                    (0.85f, new Color(0.86f, 0.15f, 0.15f, 0.45f)),
                    (1.0f, new Color(0.60f, 0.05f, 0.08f, 0.0f))
                );
                break;

            case WatcherStance.Divinity:
                auraColor = new Color("d946ef");
                bodyTint = new Color(1.0f, 0.92f, 1.0f);
                burstColor = new Color("facc15");
                particleFile = "stance_particle_soft.png";
                amount = 46;
                velMin = 35f;
                velMax = 95f;
                gravityY = -65f;
                scaleMin = 0.5f;
                scaleMax = 1.25f;
                lifetime = 1.15f;
                auraBaseAlpha = 0.62f;
                auraScale = 1.65f;
                ramp = MakeGradient(
                    (0.0f, new Color(1.0f, 0.98f, 0.82f, 0.0f)),
                    (0.2f, new Color(0.99f, 0.88f, 0.28f, 0.95f)),
                    (0.6f, new Color(0.76f, 0.52f, 0.99f, 0.72f)),
                    (1.0f, new Color(0.58f, 0.20f, 0.92f, 0.0f))
                );
                break;

            default:
                return;
        }

        if (visuals.Body != null)
            visuals.Body.Modulate = bodyTint;

        var auraRoot = new Node2D
        {
            Name = AuraNodeName,
            Position = new Vector2(0f, -145f),
            ZIndex = 1
        };
        visuals.AddChild(auraRoot);

        var glowPath = "stance_aura_glow.png".CharacterUiPath();
        var glowTex = ResourceLoader.Exists(glowPath) ? ResourceLoader.Load<Texture2D>(glowPath) : null;
        if (glowTex != null)
        {
            var additive = new CanvasItemMaterial { BlendMode = CanvasItemMaterial.BlendModeEnum.Add };

            var bgGlow = new Sprite2D
            {
                Texture = glowTex,
                Material = additive,
                ZIndex = -1,
                Scale = new Vector2(auraScale, auraScale),
                Modulate = new Color(auraColor.R, auraColor.G, auraColor.B, auraBaseAlpha)
            };
            auraRoot.AddChild(bgGlow);

            // Subtle looping pulse animation
            var pulse = bgGlow.CreateTween();
            pulse.SetLoops();
            pulse.TweenProperty(bgGlow, "scale", new Vector2(auraScale * 1.10f, auraScale * 1.10f), 0.85)
                .SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
            pulse.Parallel().TweenProperty(bgGlow, "modulate:a", Math.Min(0.9f, auraBaseAlpha + 0.16f), 0.85)
                .SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
            pulse.TweenProperty(bgGlow, "scale", new Vector2(auraScale * 0.94f, auraScale * 0.94f), 0.85)
                .SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
            pulse.Parallel().TweenProperty(bgGlow, "modulate:a", Math.Max(0.22f, auraBaseAlpha - 0.14f), 0.85)
                .SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);

            // Divinity gets a second golden halo ring
            if (stance == WatcherStance.Divinity)
            {
                var goldRing = new Sprite2D
                {
                    Texture = glowTex,
                    Material = additive,
                    ZIndex = -1,
                    Scale = new Vector2(auraScale * 0.85f, auraScale * 0.85f),
                    Modulate = new Color(0.98f, 0.80f, 0.08f, 0.45f)
                };
                auraRoot.AddChild(goldRing);
                var spin = goldRing.CreateTween();
                spin.SetLoops();
                spin.TweenProperty(goldRing, "scale", new Vector2(auraScale * 1.18f, auraScale * 1.18f), 1.1)
                    .SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
                spin.TweenProperty(goldRing, "scale", new Vector2(auraScale * 0.82f, auraScale * 0.82f), 1.1)
                    .SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
            }

            // Entry shockwave ring burst
            if (playEntryBurst)
            {
                var burst = new Sprite2D
                {
                    Texture = glowTex,
                    Material = additive,
                    ZIndex = 2,
                    Scale = new Vector2(0.4f, 0.4f),
                    Modulate = new Color(burstColor.R, burstColor.G, burstColor.B, 0.85f)
                };
                auraRoot.AddChild(burst);
                var bt = burst.CreateTween();
                bt.TweenProperty(burst, "scale", new Vector2(2.2f, 2.2f), 0.45)
                    .SetTrans(Tween.TransitionType.Cubic).SetEase(Tween.EaseType.Out);
                bt.Parallel().TweenProperty(burst, "modulate:a", 0.0f, 0.45)
                    .SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.In);
                bt.TweenCallback(Callable.From(() => burst.QueueFree()));

                room.PlaySplashVfx(creature, burstColor);
            }
        }

        // Cross-platform CPU particles (Windows D3D12 & macOS Metal safe)
        var pPath = particleFile.CharacterUiPath();
        var pTex = ResourceLoader.Exists(pPath) ? ResourceLoader.Load<Texture2D>(pPath) : null;
        var particles = new CpuParticles2D
        {
            Name = "StanceParticles",
            Texture = pTex,
            Amount = amount,
            Lifetime = lifetime,
            Preprocess = 0.35,
            LocalCoords = true,
            EmissionShape = CpuParticles2D.EmissionShapeEnum.Rectangle,
            EmissionRectExtents = new Vector2(75f, 110f),
            Direction = new Vector2(0f, -1f),
            Spread = stance == WatcherStance.Wrath ? 22f : 32f,
            Gravity = new Vector2(0f, gravityY),
            InitialVelocityMin = velMin,
            InitialVelocityMax = velMax,
            ScaleAmountMin = scaleMin,
            ScaleAmountMax = scaleMax,
            ColorRamp = ramp,
            Material = new CanvasItemMaterial { BlendMode = CanvasItemMaterial.BlendModeEnum.Add }
        };
        auraRoot.AddChild(particles);
        particles.Emitting = true;
    }

    private static Gradient MakeGradient(params (float offset, Color color)[] stops)
    {
        var g = new Gradient();
        // Replace default 2 stops
        g.SetOffset(0, stops[0].offset);
        g.SetColor(0, stops[0].color);
        g.SetOffset(1, stops[^1].offset);
        g.SetColor(1, stops[^1].color);
        for (int i = 1; i < stops.Length - 1; i++)
            g.AddPoint(stops[i].offset, stops[i].color);
        return g;
    }
}
