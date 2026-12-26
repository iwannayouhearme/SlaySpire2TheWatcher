using System.Reflection;
using System.Runtime.Loader;

var sts2Data = @"C:\Program Files (x86)\Steam\steamapps\common\Slay the Spire 2\data_sts2_windows_x86_64";
var baseLibDir = @"C:\Program Files (x86)\Steam\steamapps\workshop\content\2868840\3737335127\BaseLib";

AssemblyLoadContext.Default.Resolving += (_, n) =>
{
    var p1 = Path.Combine(sts2Data, n.Name + ".dll");
    if (File.Exists(p1)) return Assembly.LoadFrom(p1);
    var p2 = Path.Combine(baseLibDir, n.Name + ".dll");
    if (File.Exists(p2)) return Assembly.LoadFrom(p2);
    return null;
};

var sts2 = Assembly.LoadFrom(Path.Combine(sts2Data, "sts2.dll"));
var baseLib = Assembly.LoadFrom(Path.Combine(baseLibDir, "BaseLib.dll"));

string N(Type t)
{
    if (t.IsGenericType)
        return t.Name.Split('`')[0] + "<" + string.Join(",", t.GenericTypeArguments.Select(N)) + ">";
    if (t.IsByRef) return "ref " + N(t.GetElementType()!);
    if (t.IsArray) return N(t.GetElementType()!) + "[]";
    return t.Name;
}

Type[] GetAll(Assembly a)
{
    try { return a.GetTypes(); }
    catch (ReflectionTypeLoadException e) { return e.Types.OfType<Type>().ToArray(); }
}

var stsTypes = GetAll(sts2);
var blTypes = GetAll(baseLib);

void DumpType(Type[] pool, string fullNameContains, string? memberFilter = null, bool declaredOnly = true)
{
    var matches = pool.Where(t => (t.FullName ?? t.Name).Equals(fullNameContains, StringComparison.Ordinal) || t.Name == fullNameContains).ToList();
    foreach (var t in matches)
    {
        Console.WriteLine($"=== {t.FullName} : {t.BaseType?.Name} [{string.Join(",", t.GetInterfaces().Select(N))}] ===");
        if (t.IsEnum)
        {
            Console.WriteLine("  ENUM: " + string.Join(", ", Enum.GetNames(t).Zip(Enum.GetValues(t).Cast<object>(), (n, v) => $"{n}={Convert.ToInt32(v)}")));
            continue;
        }
        var flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static;
        if (declaredOnly) flags |= BindingFlags.DeclaredOnly;
        foreach (var ctor in t.GetConstructors(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance))
            Console.WriteLine($"  ctor({string.Join(", ", ctor.GetParameters().Select(p => $"{N(p.ParameterType)} {p.Name}"))})");
        foreach (var p in t.GetProperties(flags).OrderBy(x => x.Name))
        {
            if (memberFilter != null && !p.Name.Contains(memberFilter, StringComparison.OrdinalIgnoreCase)) continue;
            var gm = p.GetGetMethod(true);
            var sm = p.GetSetMethod(true);
            Console.WriteLine($"  P {(gm?.IsPublic == true ? "+" : "-")} {N(p.PropertyType)} {p.Name} {{ {(gm != null ? "get;" : "")}{(sm != null ? "set;" : "")} }}");
        }
        foreach (var m in t.GetMethods(flags).OrderBy(x => x.Name))
        {
            if (m.Name.StartsWith("get_") || m.Name.StartsWith("set_") || m.Name.StartsWith("<")) continue;
            if (memberFilter != null && !m.Name.Contains(memberFilter, StringComparison.OrdinalIgnoreCase)) continue;
            var vis = m.IsPublic ? "+" : m.IsFamily ? "#" : "-";
            var st = m.IsStatic ? "static " : "";
            var virt = m.IsVirtual ? "virt " : "";
            var abs = m.IsAbstract ? "abs " : "";
            Console.WriteLine($"  M {vis} {st}{abs}{virt}{N(m.ReturnType)} {m.Name}({string.Join(", ", m.GetParameters().Select(p => $"{N(p.ParameterType)} {p.Name}"))})");
        }
    }
}

var mode = args.Length > 0 ? args[0] : "core";
if (mode == "core")
{
    DumpType(stsTypes, "CardRarity");
    DumpType(stsTypes, "CardType");
    DumpType(stsTypes, "TargetType");
    DumpType(stsTypes, "CardKeyword");
    DumpType(stsTypes, "CardTag");
    DumpType(stsTypes, "RelicRarity");
    DumpType(stsTypes, "PotionRarity");
    DumpType(stsTypes, "PotionUsage");
    DumpType(stsTypes, "PowerType");
    DumpType(stsTypes, "PowerStackType");
    DumpType(stsTypes, "ValueProp");
    DumpType(stsTypes, "PileType");
    DumpType(stsTypes, "CharacterGender");
}
else if (mode == "models")
{
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.CardModel", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.AbstractModel", "Modify", true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.AbstractModel", "After", true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.AbstractModel", "Before", true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.AbstractModel", "Should", true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.AbstractModel", "On", true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.PowerModel", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.RelicModel", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.PotionModel", null, true);
}
else if (mode == "cmds")
{
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.DamageCmd", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.Builders.AttackCommand", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.CreatureCmd", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.PowerCmd", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.PlayerCmd", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.CardPileCmd", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.CardCmd", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Commands.CardSelectCmd", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.CardSelection.CardSelectorPrefs", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Combat.CombatManager", "Turn", true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Combat.CombatManager", "End", true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Entities.Cards.CardEnergyCost", null, true);
}
else if (mode == "powers")
{
    var pnames = stsTypes.Where(t => t.Namespace == "MegaCrit.Sts2.Core.Models.Powers" && !t.IsAbstract).Select(t => t.Name).OrderBy(x => x).ToList();
    Console.WriteLine("Vanilla powers (" + pnames.Count + "): " + string.Join(", ", pnames));
    var rnames = stsTypes.Where(t => t.Namespace == "MegaCrit.Sts2.Core.Models.Relics" && !t.IsAbstract).Select(t => t.Name).OrderBy(x => x).ToList();
    Console.WriteLine("Starter/Boss relics sample: " + string.Join(", ", rnames.Where(n => n.Contains("Blood") || n.Contains("Ring") || n.Contains("Core") || n.Contains("Crown") || n.Contains("Lotus"))));
    var dvnames = stsTypes.Where(t => t.Namespace == "MegaCrit.Sts2.Core.Localization.DynamicVars" && !t.IsAbstract).Select(t => t.Name).OrderBy(x => x).ToList();
    Console.WriteLine("DynamicVars: " + string.Join(", ", dvnames));
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Relics.BlackBlood", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Relics.BurningBlood", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Powers.VigorPower", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Powers.PlatingPower", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Powers.TemporaryDexterityPower", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Powers.StrengthPower", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Powers.DexterityPower", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Powers.VulnerablePower", null, true);
    DumpType(stsTypes, "MegaCrit.Sts2.Core.Models.Powers.WeakPower", null, true);
}
else if (mode == "baselib")
{
    DumpType(blTypes, "BaseLib.Commands.ScryCmd", null, true);
    DumpType(blTypes, "BaseLib.Cards.Variables.ScryVar", null, true);
    DumpType(blTypes, "BaseLib.Hooks.IAfterScryed", null, true);
    DumpType(blTypes, "BaseLib.Hooks.IModifyScryAmount", null, true);
    DumpType(blTypes, "BaseLib.Abstracts.CustomCardModel", null, true);
    DumpType(blTypes, "BaseLib.Abstracts.CustomPowerModel", null, true);
    DumpType(blTypes, "BaseLib.Abstracts.CustomRelicModel", null, true);
    DumpType(blTypes, "BaseLib.Abstracts.CustomPotionModel", null, true);
    DumpType(blTypes, "BaseLib.Abstracts.CustomCardPoolModel", null, true);
    DumpType(blTypes, "BaseLib.Abstracts.CustomCharacterModel", null, true);
    DumpType(blTypes, "BaseLib.Abstracts.PlaceholderCharacterModel", null, true);
    DumpType(blTypes, "BaseLib.Patches.Localization.SimpleLoc", null, true);
    DumpType(blTypes, "BaseLib.Utils.PoolAttribute", null, true);
    DumpType(blTypes, "BaseLib.Patches.Content.CustomContentDictionary", null, true);
    var dvExt = blTypes.Where(t => (t.Name.Contains("DynamicVar") || t.Name.Contains("Scry"))).Select(t => t.FullName).OrderBy(x => x);
    Console.WriteLine("BaseLib Scry/DynamicVar types: " + string.Join(", ", dvExt));
}
else if (mode == "custom")
{
    foreach (var q in args.Skip(1))
        DumpType(stsTypes.Concat(blTypes).ToArray(), q, null, true);
}
