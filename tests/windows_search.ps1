# Times Windows Search's own index through its official query interface: first 40 paths by name.
# Uses word-start matching, which its index supports; matching inside a word times out here.
$s = Get-Service WSearch; "service: $($s.Status), $($s.StartType)"
try { $m = New-Object -ComObject Microsoft.Search.Interop.CSearchManager -ea Stop; "items indexed: $($m.GetCatalog('SystemIndex').NumberOfItems())" } catch {
  "items indexed: " + (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows Search\Gather\Windows\SystemIndex' -ea 0 | Out-String).Trim() }
$c = New-Object -ComObject ADODB.Connection
$c.CommandTimeout = 5
$c.Open("Provider=Search.CollatorDSO;Extended Properties='Application=Windows';")
foreach ($q in 'r','report','chrome','rprt','invoice march','package json') {
  $w = ($q -split ' ' | % { "CONTAINS(System.FileName, '""$_*""')" }) -join ' AND '
  $t = @(); $n = 0; $bad = 0
  1..5 | % { $x = [Diagnostics.Stopwatch]::StartNew()
    try { $r = $c.Execute("SELECT TOP 40 System.ItemPathDisplay FROM SystemIndex WHERE SCOPE='file:' AND $w"); $n = 0
      while (-not $r.EOF) { $null = $r.Fields.Item(0).Value; $n++; $r.MoveNext() }; $r.Close(); $t += $x.Elapsed.TotalMilliseconds } catch { $bad++ } }
  if ($t.Count) { $t = @($t | sort); "{0,-14} median {1,7:n1} ms  worst {2,7:n1} ms  rows {3}  failed {4}" -f $q, $t[[int][math]::Floor($t.Count / 2)], $t[-1], $n, $bad } else { "$q failed every time" }
}
$c.Close()
