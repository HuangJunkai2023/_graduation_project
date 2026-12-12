$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$projectPython=Join-Path $root 'project/qa_system/.venv-win/Scripts/python.exe'
$masterPython=Join-Path $env:USERPROFILE '.codex/skill-runtimes/ppt-master/.venv/Scripts/python.exe'
$master=Join-Path $env:USERPROFILE '.codex/skills/ppt-master/scripts'
$work=Join-Path $root 'project/qa_system/runtime/midterm-20261212'
$workspace=Join-Path $work 'template'
$delivery=Split-Path $PSScriptRoot
$template=Join-Path $root 'docs/交大ppt模板-1.pptx'
$deck=Join-Path $delivery 'OCS_Midterm_Defense_EN_v2.pptx'

function Invoke-Checked($program,[string[]]$arguments) {
    & $program @arguments
    if ($LASTEXITCODE -ne 0) {throw "Failed: $program $($arguments -join ' ')"}
}
Push-Location $root
try {
    New-Item -ItemType Directory -Force -Path $work | Out-Null
    $templateCopy=Join-Path $workspace 'sources/source.pptx'
    if (!(Test-Path -LiteralPath $templateCopy)) {
        Invoke-Checked $masterPython @('-X','utf8',(Join-Path $master 'pptx_to_svg.py'),$template,'-o',$workspace,'--inheritance-mode','both','--roundtrip')
    }
    if ((Get-FileHash -LiteralPath $template).Hash -ne (Get-FileHash -LiteralPath $templateCopy).Hash) {
        throw 'The workspace and original SWJTU template have different hashes. Use a new import workspace.'
    }
    Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot 'build_deck.py'))
    Invoke-Checked $masterPython @('-X','utf8',(Join-Path $master 'svg_authoring_view.py'),(Join-Path $workspace 'authoring-svg-flat'),'--refresh-summary')
    Invoke-Checked $masterPython @('-X','utf8',(Join-Path $master 'svg_quality_checker.py'),$workspace,'--roundtrip','--json')
    Invoke-Checked $masterPython @('-X','utf8',(Join-Path $master 'svg_to_pptx.py'),$workspace,'--roundtrip','--with-notes','--no-animations','--primary-language','en-GB','-o',$deck)
    Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot 'finalize_presentation.py'))
    Invoke-Checked $masterPython @('-X','utf8',(Join-Path $master 'source_to_md/ppt_to_md.py'),$deck,'-o',(Join-Path $workspace 'validation/readback.md'))
    & (Join-Path $PSScriptRoot 'render_powerpoint.ps1')
    if ($env:OCS_SLIDES_ONLY) { return }
    & (Join-Path $PSScriptRoot 'rehearse.ps1')
    foreach ($builder in 'build_training.py','build_handout.py','build_school.py') {
        Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot $builder))
    }
    $office=Join-Path $root 'project/qa_system/runtime/tooling/libreoffice/program/soffice.com'
    if (!(Test-Path -LiteralPath $office)) { $office=(Get-Command soffice -ErrorAction Stop).Source }
    $schoolDir=Join-Path $delivery 'school'
    $converted=Join-Path $work 'school-pdf'
    New-Item -ItemType Directory -Force -Path $converted | Out-Null
    $profile=[Uri]::new((Join-Path $work 'school-lo-profile')).AbsoluteUri
    foreach($word in Get-ChildItem -LiteralPath $schoolDir -Filter '*.docx') {
        Invoke-Checked $office @("-env:UserInstallation=$profile",'--headless','--convert-to','pdf','--outdir',$converted,$word.FullName)
        $name=$word.BaseName+'.pdf'
        Copy-Item -LiteralPath (Join-Path $converted $name) -Destination (Join-Path $schoolDir $name) -Force
    }
    Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot 'render_previews.py'))
    Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot 'practice.py'))
    Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot 'bibliography.py'))
    $nodeHome=Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    $node=Join-Path $nodeHome 'bin/node.exe'
    $savedNodePath=$env:NODE_PATH
    try {
        if (Test-Path -LiteralPath $node) {
            $env:NODE_PATH=Join-Path $nodeHome 'node_modules'
        } else {
            $node=(Get-Command node -ErrorAction Stop).Source
        }
        foreach ($task in 'reading_pack.cjs','practice_test.cjs') {
            Invoke-Checked $node @((Join-Path $PSScriptRoot $task))
        }
    } finally { $env:NODE_PATH=$savedNodePath }
    Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot 'usb.py'))
    Invoke-Checked $projectPython @('-X','utf8',(Join-Path $PSScriptRoot 'validate_delivery.py'))
} finally {Pop-Location}
