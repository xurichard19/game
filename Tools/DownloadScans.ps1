# Restore the original JPEGs for the textures in Content/Scans.
# Poly Haven CC0 sources and artist credits are in docs/assets.md.
$ErrorActionPreference = 'Stop'
$destination = Join-Path (Split-Path -Parent $PSScriptRoot) 'Saved/Dev/AssetCheck'
$null = [System.IO.Directory]::CreateDirectory($destination)

# MD5 checksums published at https://api.polyhaven.com/files/{asset_id}
$checksums = [ordered]@{
    'dark_rock_02_diff_2k.jpg'         = '492ae574844fa49cba63aee89ef226d1'
    'dark_rock_02_nor_dx_2k.jpg'       = 'f3602096dcaa42da594b307072501e86'
    'dark_rock_02_arm_2k.jpg'          = '97fb8a2c3fcef2e1679c709c386311ca'
    'mossy_stone_wall_diff_2k.jpg'     = '1f0ff600e455874379c78ab97c7680b4'
    'mossy_stone_wall_nor_dx_2k.jpg'   = '67f026aa870cf2627f81391d0f1b0ac0'
    'mossy_stone_wall_arm_2k.jpg'      = '106e0815da1a746ee9e464a90fb26645'
    'mossy_cobblestone_diff_2k.jpg'    = 'e6434e35cfcddd0787452ed4684f77cd'
    'mossy_cobblestone_nor_dx_2k.jpg'  = '1d55c8eafecea5711ab3cc8477c8a6b5'
    'mossy_cobblestone_arm_2k.jpg'     = '6037f4b5be92d679d6572a2c212808ac'
    'sparse_grass_diff_2k.jpg'         = 'b181e9c61bae87c1bb9b14eecd767d65'
    'overcast_soil_puresky.jpg'        = '6e690e8cd4e7aef6f5c04cca62619331'
}

$base = 'https://dl.polyhaven.org/file/ph-assets'
$downloaded = 0
foreach ($name in $checksums.Keys) {
    $path = Join-Path $destination $name
    if (Test-Path -LiteralPath $path) {
        continue
    }
    if ($name -eq 'overcast_soil_puresky.jpg') {
        $url = "$base/HDRIs/extra/Tonemapped%20JPG/$name"
    } else {
        $id = $name -replace '_(diff|nor_dx|arm)_2k\.jpg$', ''
        $url = "$base/Textures/jpg/2k/$id/$name"
    }

    # Validate beside the target so an interrupted transfer cannot leave a partial JPEG.
    $temp = "$path.$([guid]::NewGuid()).part"
    try {
        Write-Output "Downloading $name"
        Invoke-WebRequest -Uri $url -OutFile $temp -UseBasicParsing -TimeoutSec 120
        if ((Get-FileHash -LiteralPath $temp -Algorithm MD5).Hash -ne $checksums[$name]) {
            throw "Checksum mismatch for $name. Download discarded."
        }
        [System.IO.File]::Move($temp, $path)
        $downloaded++
    } finally {
        [System.IO.File]::Delete($temp)
    }
}
Write-Output "Downloaded $downloaded files. Kept $($checksums.Count - $downloaded) existing files."
