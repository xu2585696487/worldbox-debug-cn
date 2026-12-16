using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Text;

public class ILDump {
    static string managed = Environment.GetEnvironmentVariable("WB_MANAGED") ?? @"D:\steam\steamapps\common\worldbox\worldbox_Data\Managed";
    static Assembly asm;
    static Dictionary<short, OpCode> ops = new Dictionary<short, OpCode>();
    static void InitOps() {
        foreach (var f in typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static)) {
            var op = (OpCode)f.GetValue(null);
            ops[op.Value] = op;
        }
    }
    static Module mod;
    static string ModName(int token) {
        try { return mod.ResolveMethod(token).DeclaringType.FullName + "." + mod.ResolveMethod(token).Name; } catch {}
        try { return mod.ResolveField(token).DeclaringType.FullName + "." + mod.ResolveField(token).Name; } catch {}
        try { return mod.ResolveType(token).FullName; } catch {}
        try { return mod.ResolveMember(token).ToString(); } catch {}
        return "tok:" + token.ToString("X8");
    }
    static string Decode(MethodBase mb) {
        var body = mb.GetMethodBody();
        if (body == null) return "  (no body)";
        var il = body.GetILAsByteArray();
        var sb = new StringBuilder();
        int i = 0;
        while (i < il.Length) {
            int start = i;
            short code = il[i++];
            if (code == 0xFE) code = (short)(0xFE00 | il[i++]);
            OpCode op;
            if (!ops.TryGetValue(code, out op)) { sb.AppendLine("  @" + start.ToString("X4") + " ??" + code.ToString("X")); break; }
            string operand = "";
            switch (op.OperandType) {
                case OperandType.InlineNone: break;
                case OperandType.ShortInlineI: operand = ((sbyte)il[i]).ToString(); i += 1; break;
                case OperandType.InlineI: operand = BitConverter.ToInt32(il, i).ToString(); i += 4; break;
                case OperandType.InlineI8: operand = BitConverter.ToInt64(il, i).ToString(); i += 8; break;
                case OperandType.ShortInlineR: operand = BitConverter.ToSingle(il, i).ToString(); i += 4; break;
                case OperandType.InlineR: operand = BitConverter.ToDouble(il, i).ToString(); i += 8; break;
                case OperandType.ShortInlineBrTarget: operand = "IL_" + (i + 1 + (sbyte)il[i]).ToString("X4"); i += 1; break;
                case OperandType.InlineBrTarget: operand = "IL_" + (i + 4 + BitConverter.ToInt32(il, i)).ToString("X4"); i += 4; break;
                case OperandType.ShortInlineVar: operand = il[i].ToString(); i += 1; break;
                case OperandType.InlineVar: operand = BitConverter.ToUInt16(il, i).ToString(); i += 2; break;
                case OperandType.InlineString: { int t = BitConverter.ToInt32(il, i); i += 4; try { operand = "\"" + mod.ResolveString(t) + "\""; } catch { operand = "str:" + t.ToString("X8"); } break; }
                case OperandType.InlineField:
                case OperandType.InlineMethod:
                case OperandType.InlineType:
                case OperandType.InlineTok: { int t = BitConverter.ToInt32(il, i); i += 4; operand = ModName(t); break; }
                case OperandType.InlineSig: { int t = BitConverter.ToInt32(il, i); i += 4; operand = "sig:" + t.ToString("X8"); break; }
                case OperandType.InlineSwitch: { int n = BitConverter.ToInt32(il, i); i += 4; int baseOff = i + 4 * n; var tg = new List<string>(); for (int k = 0; k < n; k++) { tg.Add("IL_" + (baseOff + BitConverter.ToInt32(il, i)).ToString("X4")); i += 4; } operand = string.Join(",", tg.ToArray()); break; }
                default: operand = "?"; break;
            }
            sb.AppendLine("  IL_" + start.ToString("X4") + ": " + op.Name + " " + operand);
        }
        return sb.ToString();
    }
    public static void Main(string[] args) {
        InitOps();
        var handler = new ResolveEventHandler((s, e) => {
            string name = new AssemblyName(e.Name).Name;
            string p = System.IO.Path.Combine(managed, name + ".dll");
            if (System.IO.File.Exists(p)) return Assembly.ReflectionOnlyLoadFrom(p);
            return null;
        });
        AppDomain.CurrentDomain.ReflectionOnlyAssemblyResolve += handler;
        string targetDll = Environment.GetEnvironmentVariable("WB_TARGET_DLL") ?? System.IO.Path.Combine(managed, "Assembly-CSharp.dll");
        asm = Assembly.ReflectionOnlyLoadFrom(targetDll);
        Type[] types;
        try { types = asm.GetTypes(); } catch (ReflectionTypeLoadException ex) { types = ex.Types.Where(t => t != null).ToArray(); }
        mod = asm.ManifestModule;
        string mode = args[0];
        if (mode == "asm") { foreach (var t in types) { MethodInfo[] mis; try { mis = t.GetMethods(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static|BindingFlags.DeclaredOnly); } catch { continue; } foreach (var m in mis) { if (m.Name.IndexOf(args[1], StringComparison.OrdinalIgnoreCase) >= 0) Console.WriteLine(t.FullName + "::" + m.Name); } } } else if (mode == "list") {
            foreach (var t in types) if (t.FullName.IndexOf(args[1], StringComparison.OrdinalIgnoreCase) >= 0) Console.WriteLine(t.FullName);
        } else if (mode == "type") {
            foreach (var t in types) {
                if (t.FullName != args[1]) continue;
                Console.WriteLine("TYPE " + t.FullName);
                try { Console.WriteLine("  base: " + t.BaseType); } catch {}
                foreach (var f in t.GetFields(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static|BindingFlags.DeclaredOnly)) {
                    string fv = "";
                    try { if (f.IsStatic && f.IsLiteral) fv = " = " + f.GetRawConstantValue(); } catch {}
                    Console.WriteLine("  FIELD " + (f.IsStatic?"static ":"") + f.FieldType.Name + " " + f.Name + fv);
                }
                foreach (var p in t.GetProperties(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static|BindingFlags.DeclaredOnly)) Console.WriteLine("  PROP " + p.PropertyType.Name + " " + p.Name);
                foreach (var c in t.GetConstructors(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static)) {
                    Console.WriteLine("  CTOR(" + string.Join(", ", c.GetParameters().Select(x => x.ParameterType.Name + " " + x.Name).ToArray()) + ")");
                    if (args.Length > 2 && args[2] == "il") Console.WriteLine(Decode(c));
                }
                MethodInfo[] mis = new MethodInfo[0]; try { mis = t.GetMethods(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static|BindingFlags.DeclaredOnly); } catch (Exception ex) { Console.WriteLine("  (methods load error: " + ex.Message + ")"); }
                for (int mi = 0; mi < mis.Length; mi++) { var m = mis[mi]; string sig = ""; try { sig = "  METHOD " + (m.IsStatic?"static ":"") + m.ReturnType.Name + " " + m.Name + "(" + string.Join(", ", m.GetParameters().Select(x => "p" + x.Position).ToArray()) + ")"; } catch { sig = "  METHOD " + m.Name + " (sig error)"; } Console.WriteLine(sig); if (args.Length > 2 && args[2] == "il") { try { Console.WriteLine(Decode(m)); } catch (Exception ex) { Console.WriteLine("  (IL decode error: " + ex.Message + ")"); } } }
            }
        } else if (mode == "strings") {
            // dump all ldstr in methods whose declaring type or any string/operand matches pattern
            string pat = args[1];
            foreach (var t in types) {
                foreach (var m in t.GetMethods(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static|BindingFlags.DeclaredOnly).Cast<MethodBase>().Concat(t.GetConstructors(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static))) {
                    string d;
                    try { d = Decode(m); } catch { continue; }
                    if (d.IndexOf(pat, StringComparison.OrdinalIgnoreCase) >= 0 || t.FullName.IndexOf(pat, StringComparison.OrdinalIgnoreCase) >= 0) {
                        var lines = d.Split('\n').Where(l => l.Contains("ldstr") || l.Contains(pat)).ToArray();
                        if (lines.Length > 0) {
                            Console.WriteLine("=== " + t.FullName + " :: " + m.Name);
                            foreach (var l in lines) Console.WriteLine(l.TrimEnd());
                        }
                    }
                }
            }
        }
    }
}

