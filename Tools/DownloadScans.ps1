# Restore the original JPEGs for the textures in Content/Scans.
# Poly Haven CC0 sources and artist credits are in docs/assets.md.
$ErrorActionPreference = 'Stop'
$destination = Join-Path (Split-Path -Parent $PSScriptRoot) 'Saved/Dev/AssetCheck'
$null = [System.IO.Directory]::CreateDirectory($destination)

# MD5 checksums published at https://api.polyhaven.com/files/{asset_id}
$checksums = [ordered]@{
    'aerial_grass_rock_diff_2k.jpg'    = '024018554c0002620127749d1f585f3d'
    'aerial_grass_rock_nor_dx_2k.jpg'  = '55466b239d3781482d22fc3387b76b73'
    'aerial_grass_rock_arm_2k.jpg'     = '1491ee517b5cf713639f3add1b91c933'
    'rocky_trail_diff_2k.jpg'          = '7327bf7d48d33688fb12465222ee3f22'
    'rocky_trail_nor_dx_2k.jpg'        = 'fd65fe18c72f4d66cd75cd9ed4703686'
    'rocky_trail_arm_2k.jpg'           = '97daa9ca7cc355d7fe3389a1b555a407'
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
    'sparse_grass_nor_dx_2k.jpg'       = '61bd9f973de0f3322b42184302120873'
    'sparse_grass_arm_2k.jpg'          = 'd30e667f7d576bc19fface66e98f7ce2'
    'grass_path_2_diff_2k.jpg'         = 'e03c3884e3a1f13dc838a4eee9af4dab'
    'grass_path_2_nor_dx_2k.jpg'       = '3dc47a0b7c7cc036d6267fedbf7affb0'
    'grass_path_2_arm_2k.jpg'          = '91b2b0d6552ae3e68bf1131709b0ac87'
    'castle_wall_slates_diff_4k.jpg'   = 'a01159df7b74ca72931f912b9b176f21'
    'castle_wall_slates_nor_dx_4k.jpg' = 'd0210947318efabfb5736ee42aaa9fe9'
    'castle_wall_slates_arm_4k.jpg'    = 'a17d3a7c970a6dfc1b40f9d974ea7c95'
    'castle_wall_slates_disp_4k.jpg'   = '358bd9cd09cbef6a5f729c934a0b6a41'
    'rock_face_03_diff_4k.jpg'         = '50105980b509029b9040f43b1f6ddc71'
    'rock_face_03_nor_dx_4k.jpg'       = '014794928edd4662f7270253e9c6054e'
    'rock_face_03_arm_4k.jpg'          = '9c0157d5fe76966bdd0dfce965e14ad2'
    'dark_wooden_planks_diff_4k.jpg'   = '70d434b2df3799476a2c5c716d673c73'
    'dark_wooden_planks_nor_dx_4k.jpg' = '1cdaa5c610b76c4dd472ea3fa4e0563d'
    'dark_wooden_planks_arm_4k.jpg'    = '874276aaf2b7be1bcd28c0736cc3b2d8'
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
        if ($name -notmatch '^(.+)_(diff|nor_dx|arm|disp)_([24]k)\.jpg$') {
            throw "Unknown scan filename: $name"
        }
        $url = "$base/Textures/jpg/$($Matches[3])/$($Matches[1])/$name"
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
