# Windows equivalent of the Makefile:  .\tasks.ps1 <target>
param([Parameter(Mandatory = $true)][string]$Target, [string[]]$Rest)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$py = if (Test-Path .venv\Scripts\python.exe) { '.venv\Scripts\python.exe' } else { 'python' }

switch ($Target) {
  'venv'     { python -m venv .venv; & .venv\Scripts\python.exe -m pip install -U pip; & .venv\Scripts\python.exe -m pip install -r requirements.txt }
  'bus'      { docker compose up -d pubsub; if ($?) { & $py -m kpi_bus.setup_bus } }
  'db'       { Get-ChildItem sql\0*.sql | Sort-Object Name | ForEach-Object { & $py scripts\run_sql.py $_.FullName; if ($LASTEXITCODE) { throw "failed: $($_.Name)" } } }
  'catalog'  { & $py catalog\build_agent_catalog.py }
  'fixtures' { & $py evals\make_fixtures.py }
  'up'       { & $py -m honcho start }
  'send'     { & $py scripts\send_anomaly.py evals\fixtures\S2_top_down.json }
  'tail'     { & $py scripts\tail_bus.py }
  'console'  { Start-Process http://localhost:8000 }
  'test'     { & $py -m pytest -q @Rest }
  'evals'    { & $py evals\runner.py }
  default    { throw "unknown target '$Target'" }
}
