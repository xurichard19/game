# Restore Blackthorn Project's CC0 model and material sources for Blender.
# Paths and MD5 checksums come from https://api.polyhaven.com/files/{asset_id}.
$ErrorActionPreference = 'Stop'
$root = Join-Path (Split-Path -Parent $PSScriptRoot) 'Saved/Dev/ForestSources'
$base = 'https://dl.polyhaven.org/file/ph-assets'
$checksums = [ordered]@{
    'Textures/jpg/2k/dark_wooden_planks/dark_wooden_planks_arm_2k.jpg' = '7e25bc0cd9f2cb69bdd47b81c6b31a97'
    'Textures/jpg/2k/dark_wooden_planks/dark_wooden_planks_diff_2k.jpg' = 'e6ae2fe585184c16343c56b833eddbf8'
    'Textures/jpg/2k/dark_wooden_planks/dark_wooden_planks_nor_dx_2k.jpg' = '379e242030f472c63a9c163b0e5ce4ee'
    'Models/gltf/2k/fern_02/fern_02_2k.gltf' = '904c73900125e017f5e76ac1cdd906fe'
    'Models/gltf/8k/fern_02/fern_02.bin' = 'c061e9255f7d36ae9ce0e92ef3e100b2'
    'Models/jpg/2k/fern_02/fern_02_alpha_2k.jpg' = 'd40d1b382fc02a7d4f78a358b206ace5'
    'Models/jpg/2k/fern_02/fern_02_arm_2k.jpg' = '7f7b46e813a3cb4811405191de0ecdce'
    'Models/jpg/2k/fern_02/fern_02_diff_2k.jpg' = 'ba8bbb9dc9ff55bdc081565cd926d776'
    'Models/jpg/2k/fern_02/fern_02_nor_dx_2k.jpg' = 'b56f5a028d42bc888f624db5c7204820'
    'Models/jpg/2k/fern_02/fern_02_nor_gl_2k.jpg' = '00936dff4661dc9fe1f2fbe6c000615a'
    'Models/gltf/2k/fir_tree_01/fir_tree_01_2k.gltf' = '937cc3176a17f40d47d655c54571dbd7'
    'Models/gltf/8k/fir_tree_01/fir_tree_01.bin' = '26d2bf6d4d2e32d3524e8fa3760f643f'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_bark_arm_2k.jpg' = '1ffec60c862633f2bb5c47f2102651cf'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_bark_diff_2k.jpg' = 'e9375177560503904ece137474cfde0b'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_bark_nor_gl_2k.jpg' = '5fa93c73d145cacdb258a29e3860a1ae'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_a_arm_2k.jpg' = '7f6bfdfd4987848b09b119cc1294e177'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_a_diff_2k.jpg' = '44fd71883c0e29551243c8937c47b65c'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_a_nor_gl_2k.jpg' = '97ce92fcba67201ace1c4ed3d6e154f6'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_b_arm_2k.jpg' = '3d0e1b965f2ac48b894d259e4ec5f10c'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_b_diff_2k.jpg' = 'cba156ed09519ca12bea8c7ff90585ee'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_b_nor_gl_2k.jpg' = '007dee669d056d81043ed0d171a731c2'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_c_arm_2k.jpg' = 'dc245badb3d2d389e41f2780861a069b'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_c_diff_2k.jpg' = 'd3b48fba7c02c8a962e8848716293937'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_c_nor_gl_2k.jpg' = '84612b5efe7fb059c4cc74d75b6f519f'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_twig_alpha_2k.jpg' = '2adf3baea4bc1efc98693c5427cd872f'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_twig_arm_2k.jpg' = '2fcac76cebb4f5fdc7fba2f31e02a490'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_twig_diff_2k.jpg' = '6d023f52dab632b031a2ab8e5a27541f'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_twig_mask_2k.jpg' = '5b74292efcbcafd7a3908f9cd00cf2ad'
    'Models/jpg/2k/fir_tree_01/fir_tree_01_twig_nor_gl_2k.jpg' = '2072f6b164184f0ca9b41f8623bfec06'
    'Textures/jpg/2k/forest_leaves_02/forest_leaves_02_arm_2k.jpg' = '4b476f0e4b633b2aef621afda5209baf'
    'Textures/jpg/2k/forest_leaves_02/forest_leaves_02_diffuse_2k.jpg' = 'b7837ba1c51fb0e11af36d6b4e225c20'
    'Textures/jpg/2k/forest_leaves_02/forest_leaves_02_nor_dx_2k.jpg' = '3e1bac9be12674ebbabb3319cba30f4a'
    'Textures/jpg/2k/mossy_rock/mossy_rock_arm_2k.jpg' = '7aa8634ba2202439a413113c9e617b83'
    'Textures/jpg/2k/mossy_rock/mossy_rock_diff_2k.jpg' = '8e55bbeeef1db0d2d0cae85515812c46'
    'Textures/jpg/2k/mossy_rock/mossy_rock_nor_dx_2k.jpg' = '81add85cd2c93ee7dd4c33c522f0b5be'
    'Models/gltf/2k/rock_moss_set_01/rock_moss_set_01_2k.gltf' = 'c45cebb55c848a11233126f691557ca0'
    'Models/gltf/8k/rock_moss_set_01/rock_moss_set_01.bin' = '207a51c9f56d34732e9814bbf9cc07b1'
    'Models/jpg/2k/rock_moss_set_01/rock_moss_set_01_arm_2k.jpg' = '576831f224e79a5ad2e159c2e76cf269'
    'Models/jpg/2k/rock_moss_set_01/rock_moss_set_01_diff_2k.jpg' = 'd3e1292c9e34bd6b4a236698a1b41290'
    'Models/jpg/2k/rock_moss_set_01/rock_moss_set_01_nor_dx_2k.jpg' = 'eecec091febc1d67a9749df1a9d58d51'
    'Models/jpg/2k/rock_moss_set_01/rock_moss_set_01_nor_gl_2k.jpg' = '88be6d9cf2927a09182e2bfccc9b8b56'
    'Models/jpg/2k/rock_moss_set_01/rock_moss_set_01_rough_2k.jpg' = 'f7b3045b503fbde038598f8586ac25ef'
    'Textures/jpg/2k/roof_slates_02/roof_slates_02_arm_2k.jpg' = '956eb0bc1bea3356195f298b8458ef4c'
    'Textures/jpg/2k/roof_slates_02/roof_slates_02_diff_2k.jpg' = '2bd2c8593d8cbaea04878203be4bc7ad'
    'Textures/jpg/2k/roof_slates_02/roof_slates_02_nor_dx_2k.jpg' = 'ed6a78530ae1a73b358a01879dd951d9'
    'Textures/jpg/2k/worn_cracked_plaster/worn_cracked_plaster_arm_2k.jpg' = '2d0d3ef86b3c3c9c79cccc8921119b68'
    'Textures/jpg/2k/worn_cracked_plaster/worn_cracked_plaster_diff_2k.jpg' = '6f8be501897694a4d197b5f009e6e409'
    'Textures/jpg/2k/worn_cracked_plaster/worn_cracked_plaster_nor_dx_2k.jpg' = '3be5a5e82d7115aaff6ef0bf185a5ec1'
}

$downloaded = 0
foreach ($source in $checksums.Keys) {
    # Preserve the relative paths used by the glTF files. Poly Haven shares
    # the same mesh buffer across resolutions under its 8k directory.
    $kind, $format, $resolution, $id, $file = $source.Split('/')
    $dir = $root
    if ($kind -eq 'Models') {
        $dir = Join-Path $root $id
        if ($format -eq 'jpg') {
            $dir = Join-Path $dir 'textures'
        }
    }
    $path = Join-Path $dir $file
    if (Test-Path -LiteralPath $path) {
        continue
    }
    $null = [System.IO.Directory]::CreateDirectory($dir)
    $temp = "$path.$([guid]::NewGuid()).part"
    try {
        Write-Output "Downloading $file"
        Invoke-WebRequest -Uri "$base/$source" -OutFile $temp -UseBasicParsing -TimeoutSec 900
        if ((Get-FileHash -LiteralPath $temp -Algorithm MD5).Hash -ne $checksums[$source]) {
            throw "Checksum mismatch for $file. Download discarded."
        }
        [System.IO.File]::Move($temp, $path)
        $downloaded++
    } finally {
        [System.IO.File]::Delete($temp)
    }
}
Write-Output "Downloaded $downloaded files. Kept $($checksums.Count - $downloaded) existing files."
