param([int]$Rate=-2)
$ErrorActionPreference='Stop'
$folder=Join-Path $PSScriptRoot '../../../project/qa_system/runtime/midterm-ready'
$rows=Get-Content -Encoding UTF8 -LiteralPath "$PSScriptRoot/talk.txt"
$voice=New-Object -ComObject SAPI.SpVoice
$voice.Voice=($voice.GetVoices() | Where-Object { $_.GetDescription() -match 'Zira' } | Select-Object -First 1)
$voice.Rate=$Rate
$data=for($i=0;$i -lt 14;$i++) {
    $text=$rows[$i].Split('|')[2]
    $wav=Join-Path $folder 'midterm_en.wav'
    $stream=New-Object -ComObject SAPI.SpFileStream
    $stream.Open($wav,3)
    try{$voice.AudioOutputStream=$stream;$null=$voice.Speak($text,0)}finally{$stream.Close()}
    $raw=[IO.File]::ReadAllBytes($wav)
    $sec=($raw.Length-44)/[BitConverter]::ToUInt32($raw,28)
    [Math]::Round($sec,2)
}
@{voice='SAPI Zira';rate=$Rate;seconds=$data} | ConvertTo-Json | Set-Content -Encoding UTF8 "$PSScriptRoot/../validation/voice.json"
$data -join ' '
($data | Measure-Object -Sum).Sum
