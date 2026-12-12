param([int]$EnglishRate=-1,[int]$ChineseRate=1)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$rows=Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $PSScriptRoot 'talk.json') | ConvertFrom-Json
$folder=Join-Path $root 'project/qa_system/runtime/midterm-20261212/rehearsal'
New-Item -ItemType Directory -Force -Path $folder | Out-Null
$voice=New-Object -ComObject SAPI.SpVoice
foreach($lang in @('en','zh')) {
    $voiceName=if($lang -eq 'en'){'Zira'}else{'Huihui'}
    $voice.Voice=($voice.GetVoices() | Where-Object { $_.GetDescription() -match $voiceName } | Select-Object -First 1)
    $voice.Rate=if($lang -eq 'en'){$EnglishRate}else{$ChineseRate}
    foreach($row in $rows | Where-Object { $_.page -le 16 }){
        foreach($route in @('full','short')){
            $property=if($route -eq 'full'){$lang}else{'short_'+$lang}
            $body=$row.$property
            if([string]::IsNullOrWhiteSpace($body)){continue}
            $path=Join-Path $folder ("{0}-{1}-{2:D2}.wav" -f $lang,$route,[int]$row.page)
            $stream=New-Object -ComObject SAPI.SpFileStream
            $stream.Open($path,3)
            try {
                $voice.AudioOutputStream=$stream
                $null=$voice.Speak($body,0)
            } finally {$stream.Close()}
        }
    }
}
@{en=$EnglishRate;zh=$ChineseRate;method='Windows SAPI Zira / Huihui; local pacing aid'} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $folder 'voices.json')
