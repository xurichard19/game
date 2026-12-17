# Run in the project root after the two 1080p Hollows checks.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$target = 'docs/design/hollows'
$checks = Get-Content -Raw 'Source/BlackthornProject/HollowsCheck.cpp'
$stops = [regex]::Matches($checks,'\{TEXT\("(\w+)"\),([\d.]+),([\d.]+),([\d.]+),')
if (!$stops.Count) { throw 'Missing views in HollowsCheck.cpp' }
$codec = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$settings = [Drawing.Imaging.EncoderParameters]::new(1)
$settings.Param[0] = [Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]91)
try {
    foreach ($sky in 'Day','Night') {
        $run = if ($sky -eq 'Day') {'Valehollows'} else {'Valehollowsnight'}
        $root = "Saved/Dev/$run/Saved/Screenshots/WindowsEditor"
        $dir = New-Item -ItemType Directory -Force -Path "$target/$sky"
        if (!(Select-String -Quiet -Pattern "HOLLOWS_CHECK PASS count=$($stops.Count) failures=0" "Saved/Logs/$run.log")) {
            throw "Missing review for $sky"
        }
        foreach ($view in $stops) {
            $name = $view.Groups[1].Value
            $image = [Drawing.Image]::FromFile((Resolve-Path "$root/$name.png").Path)
            try {
                if ($image.Width -ne 1920 -or $image.Height -ne 1080) { throw "Expected 1080p for $name" }
                $image.Save("$($dir.FullName)/$name.jpg",$codec,$settings)
            } finally { $image.Dispose() }
        }
        Write-Output "$sky $($stops.Count) frames"
    }
} finally { $settings.Dispose() }

# Draw the review chart from the same metre stations as the runtime minimap.
$plan = (Get-Content -Raw 'Source/BlackthornProject/Survey.cpp').Split([string[]]@('Hollows()'),2,[StringSplitOptions]::None)[1]
$plan = $plan.Substring(0,$plan.IndexOf('return Walks;'))
$stations = @{}
foreach ($node in [regex]::Matches($plan,'(\w+)\(([\d.]+,[\d.]+,[\d.]+)\)')) {
    $stations[$node.Groups[1].Value]=$node.Groups[2].Value
}
$edges = foreach ($walk in [regex]::Matches($plan,'(?s)Way\(\{(.+?)\}\);')) {
    $parts = foreach ($step in [regex]::Matches($walk.Groups[1].Value,'\{([\d.]+,[\d.]+,[\d.]+)\}|([a-zA-Z]+)')) {
        if ($step.Groups[1].Success) { $point=$step.Groups[1].Value }
        else { $point=$stations[$step.Groups[2].Value] }
        if (!$point) { throw "Unknown station $($step.Value)" }
        "[$point]"
    }
    "[$($parts -join ',')]"
}
if ($edges.Count -ne 10) { throw 'The passage count changed. Review the map key in Hollows.html.' }
$places = foreach ($s in $stops) {
    "$($s.Groups[1].Value):[$($s.Groups[2].Value),$($s.Groups[3].Value),$($s.Groups[4].Value)]"
}
@("// From Survey.cpp and HollowsCheck.cpp via Tools/HollowsTour.ps1",
  "const walks = [", ($edges -join ",`n"), "];", "const cameras = {$($places -join ',')};") |
    Set-Content -Encoding ascii -Path "$target/survey.js"
