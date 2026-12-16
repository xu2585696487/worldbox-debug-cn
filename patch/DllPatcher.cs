// WorldBox Debug Tools 汉化 - Assembly-CSharp.dll patcher (Mono.Cecil 0.11.6, .NET Framework 4.x)
//
// What it does
//   1. Adds a new static class  DebugToolsI18n  with a static Dictionary<string,string> Map
//      (keys = DebugOption enum names = UiDebugButton GameObject names).
//   2. Adds  DebugToolsI18n.GetDisplayName(string enumName) : string  (dictionary lookup; returns input if missing).
//   3. In UiDebugButton.Start(), inserts   call string DebugToolsI18n::GetDisplayName(string)
//      immediately before the existing  callvirt Text::set_text(string)  - i.e. the gameObject.name
//      that Start already puts on the stack is translated only for DISPLAY.
//   4. UiDebugButton.Awake() (Enum.Parse on the GameObject name) is NOT touched.
//
// Usage: DllPatcher.exe <input Assembly-CSharp.dll> <button_map.tsv> <output.dll>
// button_map.tsv: UTF-8, one "EnumName<TAB>译文" per line; blank lines and lines starting with '#' ignored.
//                 Values may use \n / \t / \\ escapes.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Mono.Cecil;
using Mono.Cecil.Cil;

internal static class DllPatcher
{
    private const string HelperTypeName = "DebugToolsI18n";

    private static int Main(string[] args)
    {
        if (args.Length != 3)
        {
            Console.Error.WriteLine("usage: DllPatcher.exe <input.dll> <button_map.tsv> <output.dll>");
            return 2;
        }
        string input = args[0], tsv = args[1], output = args[2];
        try
        {
            List<KeyValuePair<string, string>> map = ReadMap(tsv);
            if (map.Count == 0) throw new InvalidDataException("button map is empty: " + tsv);

            var resolver = new DefaultAssemblyResolver();
            string inDir = Path.GetDirectoryName(Path.GetFullPath(input));
            resolver.AddSearchDirectory(inDir);
            // also allow resolving Unity/mscorlib dependencies when the caller set WB_MANAGED
            string managed = Environment.GetEnvironmentVariable("WB_MANAGED");
            if (!string.IsNullOrEmpty(managed) && Directory.Exists(managed)) resolver.AddSearchDirectory(managed);

            var rp = new ReaderParameters
            {
                InMemory = true,
                ReadWrite = false,
                ReadingMode = ReadingMode.Immediate,
                AssemblyResolver = resolver,
            };
            AssemblyDefinition asm = AssemblyDefinition.ReadAssembly(input, rp);
            if (asm.Name.HasPublicKey)
                throw new NotSupportedException("strong-named assembly is not supported: " + asm.Name.FullName);

            ModuleDefinition module = asm.MainModule;
            if (module.GetType(HelperTypeName) != null)
                throw new InvalidOperationException("input already contains " + HelperTypeName + " (already patched?)");

            TypeDefinition ui = module.GetType("UiDebugButton");
            if (ui == null) throw new InvalidOperationException("type UiDebugButton not found");
            MethodDefinition start = ui.Methods.FirstOrDefault(m => m.Name == "Start" && !m.IsStatic && m.Parameters.Count == 0);
            if (start == null || !start.HasBody) throw new InvalidOperationException("UiDebugButton.Start() not found");
            MethodDefinition awake = ui.Methods.FirstOrDefault(m => m.Name == "Awake" && !m.IsStatic && m.Parameters.Count == 0);
            if (awake == null) throw new InvalidOperationException("UiDebugButton.Awake() not found");
            string awakeBefore = DumpBody(awake);

            Instruction setText = null;
            Instruction prev = null;
            foreach (Instruction ins in start.Body.Instructions)
            {
                MethodReference called = ins.Operand as MethodReference;
                if (ins.OpCode == OpCodes.Callvirt && called != null && called.Name == "set_text")
                {
                    setText = ins;
                    break;
                }
                prev = ins;
            }
            if (setText == null) throw new InvalidOperationException("Text.set_text call not found in UiDebugButton.Start()");
            MethodReference prevCall = prev == null ? null : prev.Operand as MethodReference;
            if (prevCall == null || prevCall.Name != "get_name")
                throw new InvalidOperationException("expected get_name immediately before set_text in Start(); refusing to patch an unexpected IL shape");

            TypeDefinition helper = BuildHelperType(module, map);
            module.Types.Add(helper);
            MethodDefinition getDisplay = helper.Methods.First(m => m.Name == "GetDisplayName");

            ILProcessor il = start.Body.GetILProcessor();
            il.InsertBefore(setText, il.Create(OpCodes.Call, getDisplay));
            if (start.Body.MaxStackSize < 2) start.Body.MaxStackSize = 2;

            string awakeAfter = DumpBody(awake);
            if (awakeBefore != awakeAfter) throw new InvalidOperationException("internal error: Awake IL changed");

            string outDir = Path.GetDirectoryName(Path.GetFullPath(output));
            if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
            asm.Write(output, new WriterParameters { WriteSymbols = false });
            asm.Dispose();

            // Re-open with Cecil and sanity-check the written image.
            AssemblyDefinition check = AssemblyDefinition.ReadAssembly(output, new ReaderParameters
            {
                InMemory = true, ReadWrite = false, ReadingMode = ReadingMode.Immediate, AssemblyResolver = resolver,
            });
            ModuleDefinition cm = check.MainModule;
            TypeDefinition ch = cm.GetType(HelperTypeName);
            MethodDefinition cs = cm.GetType("UiDebugButton").Methods.First(m => m.Name == "Start" && m.Parameters.Count == 0);
            if (ch == null) throw new InvalidOperationException("verification failed: helper type missing after write");
            string csIl = DumpBody(cs);
            if (!csIl.Contains("DebugToolsI18n::GetDisplayName") || !csIl.Contains("set_text"))
                throw new InvalidOperationException("verification failed: Start() does not call DebugToolsI18n.GetDisplayName");
            check.Dispose();

            Console.WriteLine("OK: patched " + map.Count + " button names -> " + Path.GetFullPath(output));
            Console.WriteLine("--- UiDebugButton.Start() after patch ---");
            Console.WriteLine(csIl);
            return 0;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine("ERROR: " + ex.GetType().Name + ": " + ex.Message);
            return 1;
        }
    }

    private static List<KeyValuePair<string, string>> ReadMap(string path)
    {
        var list = new List<KeyValuePair<string, string>>();
        var seen = new HashSet<string>(StringComparer.Ordinal);
        foreach (string raw in File.ReadAllLines(path, new UTF8Encoding(false)))
        {
            string line = raw.TrimEnd('\r');
            if (line.Length == 0 || line.TrimStart().StartsWith("#")) continue;
            int tab = line.IndexOf('\t');
            if (tab <= 0) throw new InvalidDataException("bad button map line (need key<TAB>value): " + line);
            string key = line.Substring(0, tab).Trim();
            string val = Unescape(line.Substring(tab + 1));
            if (key.Length == 0 || val.Length == 0) throw new InvalidDataException("empty key/value in button map: " + line);
            if (!seen.Add(key)) throw new InvalidDataException("duplicate button key: " + key);
            list.Add(new KeyValuePair<string, string>(key, val));
        }
        return list;
    }

    private static string Unescape(string s)
    {
        var sb = new StringBuilder(s.Length);
        for (int i = 0; i < s.Length; i++)
        {
            char c = s[i];
            if (c == '\\' && i + 1 < s.Length)
            {
                char n = s[i + 1];
                if (n == 'n') { sb.Append('\n'); i++; continue; }
                if (n == 't') { sb.Append('\t'); i++; continue; }
                if (n == '\\') { sb.Append('\\'); i++; continue; }
            }
            sb.Append(c);
        }
        return sb.ToString();
    }

    private static TypeDefinition BuildHelperType(ModuleDefinition module, List<KeyValuePair<string, string>> map)
    {
        TypeReference objectRef = module.TypeSystem.Object;
        TypeReference voidRef = module.TypeSystem.Void;
        TypeReference stringRef = module.TypeSystem.String;
        TypeReference boolRef = module.TypeSystem.Boolean;

        // Build Dictionary<string,string>. MemberRef signatures on a generic instance must keep the
        // generic parameters (!0 / !1) in parameter/return positions - replacing them with System.String
        // produces a MemberRef the CLR cannot bind (MissingMethodException at runtime).
        TypeReference dictDefRef = module.ImportReference(typeof(Dictionary<,>));
        TypeDefinition dictDef = dictDefRef.Resolve();
        if (dictDef == null || dictDef.GenericParameters.Count != 2)
            throw new InvalidOperationException("cannot resolve System.Collections.Generic.Dictionary`2 from mscorlib");
        GenericParameter tk = dictDef.GenericParameters[0];
        GenericParameter tv = dictDef.GenericParameters[1];
        var dictRef = new GenericInstanceType(dictDefRef);
        dictRef.GenericArguments.Add(stringRef); // TKey
        dictRef.GenericArguments.Add(stringRef); // TValue

        var dictCtor = new MethodReference(".ctor", voidRef, dictRef) { HasThis = true };
        var dictAdd = new MethodReference("Add", voidRef, dictRef) { HasThis = true };
        dictAdd.Parameters.Add(new ParameterDefinition(tk));
        dictAdd.Parameters.Add(new ParameterDefinition(tv));
        var dictContains = new MethodReference("ContainsKey", boolRef, dictRef) { HasThis = true };
        dictContains.Parameters.Add(new ParameterDefinition(tk));
        var dictGet = new MethodReference("get_Item", tv, dictRef) { HasThis = true };
        dictGet.Parameters.Add(new ParameterDefinition(tk));

        var type = new TypeDefinition(
            string.Empty, HelperTypeName,
            TypeAttributes.Public | TypeAttributes.Abstract | TypeAttributes.Sealed | TypeAttributes.BeforeFieldInit | TypeAttributes.AutoClass | TypeAttributes.AnsiClass,
            objectRef);

        var mapField = new FieldDefinition("Map", FieldAttributes.Private | FieldAttributes.Static | FieldAttributes.InitOnly, dictRef);
        type.Fields.Add(mapField);

        var cctor = new MethodDefinition(".cctor",
            MethodAttributes.Private | MethodAttributes.Static | MethodAttributes.HideBySig | MethodAttributes.SpecialName | MethodAttributes.RTSpecialName,
            voidRef);
        type.Methods.Add(cctor);
        {
            ILProcessor il = cctor.Body.GetILProcessor();
            il.Emit(OpCodes.Newobj, dictCtor);
            il.Emit(OpCodes.Stsfld, mapField);
            foreach (KeyValuePair<string, string> kv in map)
            {
                il.Emit(OpCodes.Ldsfld, mapField);
                il.Emit(OpCodes.Ldstr, kv.Key);
                il.Emit(OpCodes.Ldstr, kv.Value);
                il.Emit(OpCodes.Callvirt, dictAdd);
            }
            il.Emit(OpCodes.Ret);
        }

        var getDisplay = new MethodDefinition("GetDisplayName",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            stringRef);
        getDisplay.Parameters.Add(new ParameterDefinition("enumName", ParameterAttributes.None, stringRef));
        type.Methods.Add(getDisplay);
        {
            ILProcessor il = getDisplay.Body.GetILProcessor();
            Instruction retOriginal = il.Create(OpCodes.Ldarg_0);
            il.Emit(OpCodes.Ldarg_0);
            il.Emit(OpCodes.Brfalse, retOriginal);
            il.Emit(OpCodes.Ldsfld, mapField);
            il.Emit(OpCodes.Ldarg_0);
            il.Emit(OpCodes.Callvirt, dictContains);
            il.Emit(OpCodes.Brfalse, retOriginal);
            il.Emit(OpCodes.Ldsfld, mapField);
            il.Emit(OpCodes.Ldarg_0);
            il.Emit(OpCodes.Callvirt, dictGet);
            il.Emit(OpCodes.Ret);
            il.Append(retOriginal);
            il.Emit(OpCodes.Ret);
        }
        return type;
    }

    private static string DumpBody(MethodDefinition method)
    {
        var sb = new StringBuilder();
        foreach (Instruction ins in method.Body.Instructions)
        {
            sb.Append(ins.Offset.ToString("X4")).Append(": ").Append(ins.OpCode.Name);
            MethodReference mr = ins.Operand as MethodReference;
            FieldReference fr = ins.Operand as FieldReference;
            string s = ins.Operand as string;
            Instruction target = ins.Operand as Instruction;
            if (mr != null)
                sb.Append(' ').Append(mr.DeclaringType.FullName).Append("::").Append(mr.Name);
            else if (fr != null)
                sb.Append(' ').Append(fr.DeclaringType.FullName).Append("::").Append(fr.Name);
            else if (s != null)
                sb.Append(" \"").Append(s.Replace("\n", "\\n")).Append('"');
            else if (target != null)
                sb.Append(" IL_").Append(target.Offset.ToString("X4"));
            else if (ins.Operand != null)
                sb.Append(' ').Append(ins.Operand);
            sb.Append('\n');
        }
        return sb.ToString();
    }
}
