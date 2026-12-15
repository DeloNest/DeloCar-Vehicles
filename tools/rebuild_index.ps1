$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$carsDir = Join-Path $root 'cars'
$indexFile = Join-Path $root 'index.json'

$brands = [ordered]@{}
$totalModels = 0
$totalImages = 0

Get-ChildItem $carsDir -Directory | Sort-Object Name | ForEach-Object {
    $brandSlug = $_.Name.ToLower()
    $models = [ordered]@{}
    Get-ChildItem $_.FullName -Directory | Sort-Object Name | ForEach-Object {
        $modelSlug = $_.Name.ToLower()
        $defaultRel = $null
        $generations = @()
        Get-ChildItem $_.FullName -Filter '*.webp' -File | Sort-Object Name | ForEach-Object {
            $rel = "cars/$brandSlug/$modelSlug/$($_.Name)"
            $stem = [IO.Path]::GetFileNameWithoutExtension($_.Name).ToLower()
            if ($stem -eq 'default') {
                $defaultRel = $rel
                $totalImages++
            } elseif ($stem -match '^(\d{4})-(\d{4})$') {
                $generations += [ordered]@{ from = [int]$Matches[1]; to = [int]$Matches[2]; file = $rel }
                $totalImages++
            } elseif ($stem -match '^(\d{4})$') {
                $generations += [ordered]@{ from = [int]$Matches[1]; to = [int]$Matches[1]; file = $rel }
                $totalImages++
            }
        }
        if ($defaultRel -or $generations.Count -gt 0) {
            $entry = [ordered]@{}
            if ($defaultRel) { $entry['default'] = $defaultRel }
            if ($generations.Count -gt 0) { $entry['generations'] = $generations }
            $models[$modelSlug] = $entry
            $totalModels++
        }
    }
    if ($models.Count -gt 0) {
        $brands[$brandSlug] = $models
    }
}

$doc = [ordered]@{
    version      = 1
    base_cdn     = 'https://cdn.jsdelivr.net/gh/DeloNest/DeloCar-Vehicles@main/'
    base_raw     = 'https://raw.githubusercontent.com/DeloNest/DeloCar-Vehicles/main/'
    count_brands = $brands.Count
    count_models = $totalModels
    count_images = $totalImages
    brands       = $brands
}

$json = $doc | ConvertTo-Json -Depth 6
[IO.File]::WriteAllText($indexFile, $json + "`n", (New-Object System.Text.UTF8Encoding($false)))
Write-Output "Generated index.json: $($brands.Count) brands, $totalModels models, $totalImages images."
