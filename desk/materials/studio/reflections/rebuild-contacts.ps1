# Rebuild only the local comparison plates from the studio directory.
$ErrorActionPreference='Stop'
function Invoke-ContactStudy($room,$view,$width,$samples) {
    & .\run.ps1 reflections\contact.py $room $view $width $samples
    if($LASTEXITCODE){throw "Check $room $view"}
}
Invoke-ContactStudy lamp 'foot-set-bare,plate-set-bare,pull-set-bare' 1350 16
Invoke-ContactStudy lamp 'foot,plate,foot-set,plate-set' 1350 16
Invoke-ContactStudy lamp 'pull-set,pull-set-up,pull-set-open,pull-set-open-up' 1350 16
Invoke-ContactStudy lamp case-set 2000 16
Invoke-ContactStudy alcove 'pull,pull-up,pull-open,pull-open-up,pull-bare' 1350 16
Invoke-ContactStudy rake 'pull-set,pull-set-up,pull-set-open,pull-set-open-up,pull-set-bare' 1350 16
Invoke-ContactStudy rake case-set 2000 16
node reflections/pack-contact.cjs
if($LASTEXITCODE){throw 'Contact packaging failed'}
