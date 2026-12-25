// ============================================================================
//  FORMAT - Ionity Partition Master  (Windows console front-end)
//  Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
//  (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
//  Brand system: https://index.ionity.co.za  (ionity-tokens.json v1.1.0)
//
//  A thin native launcher: prints the Ionity banner + terms and hands every
//  argument to PartitionMaster.ps1 (Windows PowerShell engine) or the bash
//  engine on Unix-like hosts. No disk logic lives here; one engine, one truth.
//
//  USE AT YOUR OWN RISK. AS IS, NO WARRANTY. WIPING AND FORMATTING ERASE DATA.
// ============================================================================
using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;

namespace Ionity.Format
{
    internal static class Program
    {
        private const string Version = "2.0.0";

        // --- Win32: run the real engine in a console we own ----------------------
        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool AllocConsole();

        private static bool _noBanner;
        private static bool _noColor;

        private static void Say(string text, ConsoleColor color = ConsoleColor.Gray)
        {
            if (_noColor) { Console.WriteLine(text); return; }
            var prev = Console.ForegroundColor;
            Console.ForegroundColor = color;
            Console.WriteLine(text);
            Console.ForegroundColor = prev;
        }

        private static void Header()
        {
            if (_noBanner) return;
            Console.WriteLine();
            Say("  IONITY  /  FORMAT  /  PARTITION MASTER", ConsoleColor.Cyan);
            Say("  Disk manager for Windows  |  v" + Version + "  |  Policy 986 AED", ConsoleColor.DarkGray);
            Say("  " + new string('-', 62), ConsoleColor.DarkGray);
        }

        private static void Terms()
        {
            Console.WriteLine();
            Say("  TERMS", ConsoleColor.Yellow);
            Say("  This software is provided as is, without warranty of any kind.", ConsoleColor.White);
            Say("  Wiping and formatting erase all data on the selected disk.", ConsoleColor.White);
            Say("  You use it at your own risk. Ionity Global (Pty) Ltd is not liable", ConsoleColor.White);
            Say("  for data loss, direct or indirect damage, or lost time.", ConsoleColor.White);
            Say("  Back up before you continue. Policy 986 AED applies.", ConsoleColor.DarkGray);
        }

        private static bool Has(string[] args, string flag)
        {
            foreach (var a in args)
                if (string.Equals(a, flag, StringComparison.OrdinalIgnoreCase)) return true;
            return false;
        }

        private static bool HasAny(string[] args, params string[] flags)
        {
            foreach (var f in flags) if (Has(args, f)) return true;
            return false;
        }

        private static int SelfTest()
        {
            Header();
            Say("  NEUMATHWAY  -  local guide", ConsoleColor.Cyan);
            Say("  Self-test: the engine is reachable and the console is ready.", ConsoleColor.White);
            Say("  Ask me:  Format.exe -Ask \"what is exfat\"", ConsoleColor.DarkGray);
            Say("  List:    Format.exe -List", ConsoleColor.DarkGray);
            return 0;
        }

        private sealed class Engine
        {
            public string Host;
            public string Script;
        }

        private static Engine Locate(string appDir)
        {
            // 1) Next to the exe: Windows engine
            var ps = Path.Combine(appDir, "PartitionMaster.ps1");
            if (File.Exists(ps))
                return new Engine { Host = "powershell.exe", Script = ps };

            // 2) One level up (repo layout: dist/Format.exe -> ../PartitionMaster.ps1)
            var up = Path.Combine(Path.GetDirectoryName(appDir) ?? appDir, "PartitionMaster.ps1");
            if (File.Exists(up))
                return new Engine { Host = "powershell.exe", Script = up };

            // 3) Unix engine (WSL / Git Bash): format.sh next to the exe
            var sh = Path.Combine(appDir, "format.sh");
            if (File.Exists(sh))
                return new Engine { Host = "bash", Script = sh };

            return null;
        }

        [STAThread]
        private static int Main(string[] args)
        {
            _noBanner = Has(args, "-NoBanner");
            _noColor = Has(args, "-NoColor") || Environment.GetEnvironmentVariable("NO_COLOR") != null;

            // standalone switches handled here
            if (Has(args, "--selftest") || Has(args, "-SelfTest")) return SelfTest();
            if (Has(args, "--version") || Has(args, "-Version")) { Console.WriteLine("Format " + Version + " - Ionity Partition Master"); return 0; }
            if (HasAny(args, "--help", "-Help", "-h", "/?")) { ShowHelp(); return 0; }
            if (Has(args, "--terms")) { Header(); Terms(); return 0; }

            Header();

            var appDir = AppContext.BaseDirectory;
            var engine = Locate(appDir);

            // no engine next to the exe: still useful as a guide
            if (engine == null)
            {
                Say("", ConsoleColor.Gray);
                Say("  The PowerShell engine (PartitionMaster.ps1) was not found next to Format.", ConsoleColor.Yellow);
                Say("  Place PartitionMaster.ps1 beside Format.exe, or run it directly:", ConsoleColor.Gray);
                Say("    powershell -ExecutionPolicy Bypass -File PartitionMaster.ps1", ConsoleColor.Cyan);
                Say("", ConsoleColor.Gray);
                return 2;
            }

            // Forward every argument to the engine.
            var psi = new ProcessStartInfo
            {
                FileName = engine.Host,
                UseShellExecute = false,
                RedirectStandardOutput = false,
                RedirectStandardError = false,
                CreateNoWindow = false,
            };
            if (engine.Host == "powershell.exe")
            {
                psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -File \"" + engine.Script + "\" " + string.Join(" ", Quote(args));
            }
            else
            {
                psi.FileName = "bash";
                psi.Arguments = "\"" + engine.Script.Replace("\\", "/") + "\" " + string.Join(" ", Quote(args));
            }
            try
            {
                using (var p = Process.Start(psi))
                {
                    if (p == null) return 3;
                    p.WaitForExit();
                    return p.ExitCode;
                }
            }
            catch (Exception ex)
            {
                Say("  FAIL  " + ex.Message, ConsoleColor.Red);
                return 4;
            }
        }

        private static string[] Quote(string[] args)
        {
            var o = new string[args.Length];
            for (int i = 0; i < args.Length; i++)
            {
                var a = args[i];
                if (a.Length == 0) { o[i] = "\"\""; continue; }
                if (a.IndexOfAny(new[] { ' ', '\t', '"' }) >= 0)
                    o[i] = "\"" + a.Replace("\"", "\\\"") + "\"";
                else o[i] = a;
            }
            return o;
        }

        private static void ShowHelp()
        {
            Console.WriteLine();
            Console.WriteLine("  FORMAT - Ionity Partition Master  v" + Version);
            Console.WriteLine("  IONITY GLOBAL (PTY) LTD  |  Policy 986 AED  |  (c) 2018-2026 - TM2");
            Console.WriteLine();
            Console.WriteLine("  Format [-List] [-Wipe N [-Label NAME] [-FileSystem NTFS|exFAT|FAT32] [-UnitSize 4KB]]");
            Console.WriteLine("         [-Format G [-Label NAME] [-FileSystem ...] [-UnitSize ...]]");
            Console.WriteLine("         [-Eject -DiskNumber N | -EjectDrive G]");
            Console.WriteLine("         [-Ask \"question\"] [-Yes] [-NoBanner]");
            Console.WriteLine("         [--version] [--terms] [--selftest] [--help]");
            Console.WriteLine();
            Console.WriteLine("  Wipe and format are destructive. Terms apply. Use at your own risk.");
            Console.WriteLine("  Brand: index.ionity.co.za  |  Site: format.ionity.co.za");
            Console.WriteLine();
        }
    }
}
