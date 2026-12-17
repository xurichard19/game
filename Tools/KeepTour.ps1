<#
Run from the project root after two -ValeKeep -KeepStudy passes using
separate -UserDir paths. Use -AuditNight for the second run. Capture the
exterior survey views with -KeepApproach in separate folders.
#>
param(
    [string]$Day = 'Saved/Dev/Yard/KeepDay',
    [string]$Night = 'Saved/Dev/Yard/KeepNight',
    [string]$DayApproach = 'Saved/Dev/Yard/CastleProspect',
    [string]$NightApproach = 'Saved/Dev/Yard/NightProspect',
    [ValidateSet('Day','Night','Both')][string]$Lighting = 'Both',
    [string[]]$Only = @()
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$codec = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() |
    Where-Object MimeType -eq 'image/jpeg'
$quality = [Drawing.Imaging.EncoderParameters]::new(1)
$quality.Param[0] = [Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]89)
$html = Get-Content -LiteralPath 'docs/design/Keep.html' -Raw -Encoding utf8
$stops = [regex]::Matches($html,'(?m)^    \["([A-Za-z0-9]+)",')
if (!$stops.Count) { throw 'No keep views found in Keep.html' }
try {
    foreach ($sky in 'Day','Night') {
        if ($Lighting -ne 'Both' -and $Lighting -ne $sky) { continue }
        $root = if ($sky -eq 'Night') { $Night } else { $Day }
        $approach = if ($sky -eq 'Night') { $NightApproach } else { $DayApproach }
        $folder = New-Item -ItemType Directory -Force -Path "docs/design/keep/$sky"
        $count = 0
        foreach ($stop in $stops) {
            $name = $stop.Groups[1].Value
            if ($Only.Count -and $name -notin $Only) { continue }
            $run = if ($name -in 'WestSpur','WestGorge','WestSkyline','SpurBeyond','NorthGallery','SouthGallery','DownGlen','RiftWall','WestReturn') { $approach } else { $root }
            $path = (Resolve-Path "$run/Saved/Screenshots/WindowsEditor/$name.png").Path
            $image = [Drawing.Image]::FromFile($path)
            try {
                if ($image.Width -ne 1920 -or $image.Height -ne 1080) { throw "Unexpected resolution for $name" }
                $image.Save("$($folder.FullName)/$name.jpg",$codec,$quality)
                $count++
            } finally { $image.Dispose() }
        }
        Write-Output "$sky · $count views"
    }
} finally { $quality.Dispose() }
