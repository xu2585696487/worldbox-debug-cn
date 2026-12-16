// Runtime smoke test for the injected DebugToolsI18n helper.
// Loads the patched Assembly-CSharp.dll bytes (no Unity needed), calls DebugToolsI18n.GetDisplayName
// for every mapped key plus fallback sentinels. C# 5 / .NET Framework 4.x.
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;

internal static class RunPatchedHelper
{
    private static string _managedDir;

    private static Assembly Resolve(object sender, ResolveEventArgs e)
    {
        string name = new AssemblyName(e.Name).Name;
        string p = Path.Combine(_managedDir, name + ".dll");
        return File.Exists(p) ? Assembly.Load(File.ReadAllBytes(p)) : null;
    }

    private static string Unescape(string s)
    {
        var sb = new StringBuilder();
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

    private static int Main(string[] args)
    {
        if (args.Length != 3)
        {
            Console.Error.WriteLine("usage: RunPatchedHelper.exe <ManagedDir> <patched Assembly-CSharp.dll> <button_map.tsv>");
            return 2;
        }
        try
        {
            _managedDir = args[0];
            AppDomain.CurrentDomain.AssemblyResolve += Resolve;
            Assembly asm = Assembly.Load(File.ReadAllBytes(args[1]));
            Type t = asm.GetType("DebugToolsI18n");
            if (t == null) { Console.Error.WriteLine("FAIL: DebugToolsI18n type missing"); return 1; }
            MethodInfo m = t.GetMethod("GetDisplayName", BindingFlags.Public | BindingFlags.Static);
            if (m == null) { Console.Error.WriteLine("FAIL: GetDisplayName missing"); return 1; }

            int count = 0, fail = 0;
            foreach (string raw in File.ReadAllLines(args[2], new UTF8Encoding(false)))
            {
                string line = raw.TrimEnd('\r');
                if (line.Length == 0 || line.TrimStart().StartsWith("#")) continue;
                int tab = line.IndexOf('\t');
                if (tab <= 0) continue;
                string key = line.Substring(0, tab).Trim();
                string expected = Unescape(line.Substring(tab + 1));
                string actual = m.Invoke(null, new object[] { key }) as string;
                count++;
                if (actual != expected)
                {
                    fail++;
                    Console.WriteLine("FAIL map: " + key + " expected=[" + expected + "] actual=[" + actual + "]");
                }
            }
            string[][] fallbacks = new string[][]
            {
                new string[] { "__WB_UNMAPPED_SENTINEL__", "__WB_UNMAPPED_SENTINEL__" },
                new string[] { "", "" },
                new string[] { null, null },
            };
            foreach (string[] fb in fallbacks)
            {
                string actual = m.Invoke(null, new object[] { fb[0] }) as string;
                if (actual != fb[1])
                {
                    fail++;
                    Console.WriteLine("FAIL fallback: expected=[" + (fb[1] ?? "<null>") + "] actual=[" + (actual ?? "<null>") + "]");
                }
            }
            if (fail != 0) { Console.Error.WriteLine("FAIL: " + fail + " checks failed"); return 1; }
            Console.WriteLine("OK: runtime helper returned " + count + " translated names; unmapped/empty/null fallbacks preserved");
            return 0;
        }
        catch (Exception ex)
        {
            Exception e = ex;
            while (e.InnerException != null) e = e.InnerException;
            Console.Error.WriteLine("FAIL: " + e.GetType().FullName + ": " + e.Message);
            return 1;
        }
    }
}
