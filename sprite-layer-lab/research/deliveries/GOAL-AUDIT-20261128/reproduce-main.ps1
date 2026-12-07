param([string]$OutputDirectory = ('runtime/REPLAY-HANDOFF-' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfff') + '-' + [Guid]::NewGuid().ToString('N').Substring(0,6)))
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$spriteAppRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$spriteRuntime = [IO.Path]::GetFullPath((Join-Path $spriteAppRoot 'runtime'))
$spriteDestination = [IO.Path]::GetFullPath((Join-Path $spriteAppRoot $OutputDirectory))
if (-not [string]::Equals([IO.Path]::GetDirectoryName($spriteDestination), $spriteRuntime, [StringComparison]::OrdinalIgnoreCase) -or [IO.Path]::GetFileName($spriteDestination) -notmatch '^REPLAY-[A-Za-z0-9_-]+$') { throw 'Destination must be a new direct runtime/REPLAY-* directory.' }
if (Test-Path -LiteralPath $spriteDestination) { throw 'Preserve existing output: choose a fresh directory.' }
$spriteInventoryPath = Join-Path $spriteAppRoot 'evidence/experiments/R051/checkpoints/C001/inventory.json'
if ((Get-FileHash -LiteralPath $spriteInventoryPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'f27ac2e5ad98afb24a5ce22b991c647abafffb98b54d4b0bca6f43b893da3800') { throw 'R051 frozen inventory mismatch.' }
$spriteInventory = Get-Content -LiteralPath $spriteInventoryPath -Raw -Encoding UTF8 | ConvertFrom-Json
$spriteBundlePath = Join-Path $spriteAppRoot 'evidence/experiments/R051/sequences/bundle.json'
$spriteBundleRow = @($spriteInventory.files | Where-Object { $_.path -eq 'sequences/bundle.json' })
if ($spriteBundleRow.Count -ne 1 -or (Get-FileHash -LiteralPath $spriteBundlePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $spriteBundleRow[0].sha256) { throw 'Frozen bundle mismatch.' }
$spriteBundle = Get-Content -LiteralPath $spriteBundlePath -Raw -Encoding UTF8 | ConvertFrom-Json
$spriteClips = @($spriteBundle.sequences | Where-Object { $_.group -eq 'INTEGRATED' })
if (($spriteClips.direction -join ',') -ne 'N,NE,E,SE,S,SW,W,NW') { throw 'Expected eight integrated directions.' }
New-Item -ItemType Directory -Path $spriteDestination | Out-Null
$spriteRows = [Collections.Generic.List[object]]::new()
$spriteFailure = $null
Push-Location $spriteAppRoot
try {
    foreach ($spriteClipRef in $spriteClips) {
        $spriteClipPath = Join-Path $spriteAppRoot $spriteClipRef.path
        if ((Get-FileHash -LiteralPath $spriteClipPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $spriteClipRef.sha256) { throw 'Sequence hash mismatch.' }
        $spriteClip = Get-Content -LiteralPath $spriteClipPath -Raw -Encoding UTF8 | ConvertFrom-Json
        if (($spriteClip.frames.id -join ',') -ne 'F01,F02,F03,F04,F05,F06,F07,F08' -or ($spriteClip.frames.duration_ms -join ',') -ne '90,90,140,65,65,95,110,90' -or $spriteClip.total_duration_ms -ne 745) { throw 'Phase/timing mismatch.' }
        foreach ($spriteFrame in $spriteClip.frames) {
            $spriteOut = Join-Path $spriteDestination ($spriteClip.direction + '-' + $spriteFrame.id + '.png')
            $spriteLog = Join-Path $spriteDestination ($spriteClip.direction + '-' + $spriteFrame.id + '-readlog.json')
            $spriteMessage = & python tools/export_locked_frame.py --recipe $spriteFrame.recipe --output $spriteOut --read-log $spriteLog 2>&1
            if ($LASTEXITCODE -ne 0) { throw ($spriteMessage -join [Environment]::NewLine) }
            $spriteHash = (Get-FileHash -LiteralPath $spriteOut -Algorithm SHA256).Hash.ToLowerInvariant()
            if ($spriteHash -ne $spriteFrame.sha256) { throw ('Output PNG differs: ' + $spriteOut) }
            $spriteRead = Get-Content -LiteralPath $spriteLog -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($spriteRead.guide_raster_reads -ne 0) { throw 'Unexpected guide read.' }
            $spriteRows.Add([pscustomobject]@{ direction=$spriteClip.direction; frame=$spriteFrame.id; recipe=$spriteFrame.recipe; expected_sha256=$spriteFrame.sha256; actual_sha256=$spriteHash; duration_ms=$spriteFrame.duration_ms; output_ephemeral=$spriteOut; layers=@($spriteRead.raster_reads).Count; guide_raster_reads=0 })
        }
        Write-Output ('REPLAYED ' + $spriteClip.direction + ' / 8 frames')
    }
    if ($spriteRows.Count -ne 64) { throw 'Expected 64 replay outputs.' }
} catch {
    $spriteFailure = $_.Exception.Message
    throw
} finally {
    $spriteReceipt = [ordered]@{ status=$(if ($null -eq $spriteFailure -and $spriteRows.Count -eq 64) {'PASS_ALL64_FROZEN_MAIN_PNG_HASH_REPLAY'} else {'FAIL_PRESERVED_PARTIAL_OUTPUTS'}); source_version='R051-INTEGRATED'; source_inventory_sha256='f27ac2e5ad98afb24a5ce22b991c647abafffb98b54d4b0bca6f43b893da3800'; source_bundle_sha256=$spriteBundleRow[0].sha256; frames=$spriteRows.Count; directions=8; output_directory=$spriteDestination; exporter_sha256=(Get-FileHash -LiteralPath 'tools/export_locked_frame.py' -Algorithm SHA256).Hash.ToLowerInvariant(); image_calls=0; owner_review='NOT_REVIEWED'; failure=$spriteFailure; rows=@($spriteRows.ToArray()) }
    [IO.File]::WriteAllText((Join-Path $spriteDestination 'replay.json'), ($spriteReceipt | ConvertTo-Json -Depth 12), [Text.UTF8Encoding]::new($false))
    Pop-Location
}
Write-Output ('PASS 64 PNGs / receipt: ' + (Join-Path $spriteDestination 'replay.json'))
