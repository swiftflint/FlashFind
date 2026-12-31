# Drives a FlashFind process through its own window messages and pictures only its own windows.
# It never types into other programs and never captures the screen.
param([string]$Exe, [string]$Data = "test", [string]$Steps, [string]$Out = ".", [switch]$Keep, [string]$More = "")
Add-Type -ReferencedAssemblies System.Drawing @"
using System; using System.Text; using System.Drawing; using System.Runtime.InteropServices; using System.Collections.Generic;
public static class W {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  public struct R { public int l, t, r, b; }
  public static IntPtr Find(uint pid, string cls) {
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); var s = new StringBuilder(80); GetClassName(h, s, 80);
      if (p == pid && s.ToString() == cls) { found = h; return false; } return true; }, IntPtr.Zero);
    return found; }
  public static string Shot(IntPtr h, string path) {
    R r; GetWindowRect(h, out r); int w = r.r - r.l, t = r.b - r.t; if (w < 2 || t < 2) return "empty window";
    using (var b = new Bitmap(w, t)) { using (var g = Graphics.FromImage(b)) { g.Clear(Color.FromArgb(120,130,140)); var dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); } b.Save(path); }
    return w + "x" + t + " at " + r.l + "," + r.t; }
}
"@
[void][W]::SetProcessDpiAwarenessContext([IntPtr](-4))
$dir = Join-Path (Split-Path $PSScriptRoot) "build\data\$Data"
$argsText = "--data `"$dir`" $More"
$t = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath $Exe -ArgumentList $argsText -PassThru
$h = [IntPtr]::Zero
while ($t.ElapsedMilliseconds -lt 5000 -and !$p.HasExited) { $h = [W]::Find($p.Id, "FlashFindWindow"); if ($h -ne [IntPtr]::Zero -and ([W]::IsWindowVisible($h) -or $More -match "hidden")) { break }; Start-Sleep -Milliseconds 2 }
"started: visible after $($t.ElapsedMilliseconds) ms, exited=$($p.HasExited)"
if ($p.HasExited) { "exit code $($p.ExitCode)"; exit 1 }
$sh = [W]::Find($p.Id, "FlashFindSettings")
$target = $h
foreach ($s in ($Steps -split ";")) {
  if ($p.HasExited) { "PROCESS ENDED with $($p.ExitCode) before '$s'"; exit 1 }
  $k, $v = $s.Trim() -split "=", 2
  switch ($k) {
    "type" { foreach ($c in $v.ToCharArray()) { [void][W]::PostMessage($target, 0x102, [IntPtr][int]$c, [IntPtr]0) } }
    "key" { [void][W]::PostMessage($target, 0x100, [IntPtr][int]$v, [IntPtr]0) }
    "msg" { $a = $v -split ","; [void][W]::PostMessage($h, [uint32]$a[0], [IntPtr][int]$a[1], [IntPtr][int]$a[2]) }
    "click" { $a = $v -split ","; [void][W]::PostMessage($target, 0x201, [IntPtr]1, [IntPtr]([int]$a[0] + 65536 * [int]$a[1])) }
    "on" { $target = if ($v -eq "settings") { $sh } else { $h } }
    "wait" { Start-Sleep -Milliseconds ([int]$v) }
    "shot" { "shot ${v}: " + [W]::Shot($target, (Join-Path $Out "$v.png")) }
    "state" { "visible=$([W]::IsWindowVisible($h)) settings=$([W]::IsWindowVisible($sh)) front=$([W]::GetForegroundWindow() -eq $h -or [W]::GetForegroundWindow() -eq $sh)" }
    "mem" { $p.Refresh(); "memory: private {0:n1} MB, working set {1:n1} MB, cpu {2:n2} s, threads {3}, handles {4}" -f ($p.PrivateMemorySize64/1MB), ($p.WorkingSet64/1MB), $p.TotalProcessorTime.TotalSeconds, $p.Threads.Count, $p.HandleCount }
  }
}
if (!$Keep) {
  [void][W]::PostMessage($h, 0x9004, [IntPtr]0, [IntPtr]0)
  if ($p.WaitForExit(8000)) { "quit cleanly, code $($p.ExitCode)" } else { "DID NOT QUIT within 8 s"; $p.Kill() }
}
