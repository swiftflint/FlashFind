# Builds the Microsoft Store package: powershell -File tools/store.ps1 [-Name ... -Publisher ... -PublisherName ...]
# The three values come from Partner Center (Product identity) once the name is reserved. The defaults
# only work for a local test. The Store signs the package itself, so nothing is signed here.
param(
    [string]$Name = "FlashFind.Test",
    [string]$Publisher = "CN=FlashFindTest",
    [string]$PublisherName = "FlashFind contributors",
    [string]$Version = "0.1.0.0"
)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot
$out = "$root\build\store"
if (Test-Path $out) { Remove-Item -Recurse -Force $out }
New-Item -ItemType Directory "$out\Assets" | Out-Null
Copy-Item "$root\build\FlashFind.exe" $out
foreach ($f in "LICENSE", "THIRD-PARTY-NOTICES.md") { Copy-Item "$root\$f" $out }

Add-Type -AssemblyName System.Drawing
# The 256-pixel picture inside the icon file is a PNG, which .NET's own icon reader cannot open.
$ico = [IO.File]::ReadAllBytes("$root\app\assets\flashfind.ico")
$at = 6; while ($ico[$at] -ne 0) { $at += 16 }
$png = New-Object IO.MemoryStream $ico, ([BitConverter]::ToInt32($ico, $at + 12)), ([BitConverter]::ToInt32($ico, $at + 8))
$art = [System.Drawing.Image]::FromStream($png)
function Save-Tile([string]$file, [int]$w, [int]$h, [int]$side) {
    $b = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($b)
    $g.InterpolationMode = "HighQualityBicubic"
    $g.DrawImage($art, [int](($w - $side) / 2), [int](($h - $side) / 2), $side, $side)
    $g.Dispose(); $b.Save("$out\Assets\$file"); $b.Dispose()
}
Save-Tile "Logo44.png" 44 44 44
Save-Tile "Logo44.targetsize-256_altform-unplated.png" 256 256 256
Save-Tile "Logo150.png" 150 150 100
Save-Tile "StoreLogo.png" 50 50 50

$x = { param($s) [System.Security.SecurityElement]::Escape($s) }
$xml = @"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
         xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
         xmlns:uap10="http://schemas.microsoft.com/appx/manifest/uap/windows10/10"
         xmlns:desktop="http://schemas.microsoft.com/appx/manifest/desktop/windows10"
         xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
         IgnorableNamespaces="uap uap10 desktop rescap">
  <Identity Name="$(& $x $Name)" Publisher="$(& $x $Publisher)" Version="$Version" ProcessorArchitecture="x64" />
  <Properties>
    <DisplayName>FlashFind</DisplayName>
    <PublisherDisplayName>$(& $x $PublisherName)</PublisherDisplayName>
    <Logo>Assets\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0" />
  </Dependencies>
  <Resources><Resource Language="en-us" /></Resources>
  <Applications>
    <Application Id="FlashFind" Executable="FlashFind.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="FlashFind" Description="Finds files, apps and settings as you type" BackgroundColor="transparent" Square150x150Logo="Assets\Logo150.png" Square44x44Logo="Assets\Logo44.png" />
      <Extensions>
        <desktop:Extension Category="windows.startupTask" Executable="FlashFind.exe" EntryPoint="Windows.FullTrustApplication" uap10:Parameters="--hidden">
          <desktop:StartupTask TaskId="FlashFindStart" Enabled="false" DisplayName="FlashFind" />
        </desktop:Extension>
      </Extensions>
    </Application>
  </Applications>
  <Capabilities><rescap:Capability Name="runFullTrust" /></Capabilities>
</Package>
"@
[IO.File]::WriteAllText("$out\AppxManifest.xml", $xml)

$kit = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\*\x64\makeappx.exe" | Sort-Object FullName | Select-Object -Last 1
if (-not $kit) { throw "makeappx.exe not found: install the Windows SDK" }
& $kit.FullName pack /o /d $out /p "$root\build\FlashFind.msix"
if ($LASTEXITCODE) { throw "makeappx failed" }
