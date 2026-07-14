$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
py -c "import PIL" 2>$null
if ($LASTEXITCODE -ne 0) {
  Write-Host '首次运行需要安装 Pillow...' -ForegroundColor Yellow
  py -m pip install pillow
}
Start-Process pyw -ArgumentList "`"$root\windows_pet.pyw`""
