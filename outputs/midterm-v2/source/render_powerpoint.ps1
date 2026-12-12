$ErrorActionPreference='Stop'
$deck=(Resolve-Path (Join-Path $PSScriptRoot '../OCS_Midterm_Defense_EN_v2.pptx')).Path
$pdf=[IO.Path]::ChangeExtension($deck,'pdf')
$application=New-Object -ComObject PowerPoint.Application
$document=$null
try {
    $document=$application.Presentations.Open($deck,-1,0,0)
    if ($document.Slides.Count -ne 20 -or $document.SlideShowSettings.NamedSlideShows.Count -ne 2) {
        throw 'Presentation count or show definitions are incomplete.'
    }
    $document.SaveAs($pdf,32)
    Write-Output ("PowerPoint exported {0} pages with {1} custom shows." -f $document.Slides.Count,$document.SlideShowSettings.NamedSlideShows.Count)
} finally {
    if ($null -ne $document) { $document.Close() }
    if ($application.Presentations.Count -eq 0) { $application.Quit() }
}
