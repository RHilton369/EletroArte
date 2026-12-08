# build_exe.ps1 - Automação de Build Segura e Portátil
$projectDir = $PSScriptRoot
$distDir = Join-Path $projectDir "dist"
$exePath = Join-Path $distDir "EletroArte.exe"
$shortcutPath = Join-Path ([Environment]::GetFolderPath("Desktop")) "EletroArte.lnk"

Write-Host "`n=== Iniciando Build Profissional Seguro do Sistema EletroArte ===" -ForegroundColor Cyan

# 0. Sincronização de Segurança (Preservar Dados do Usuário)
Write-Host "Salvaguardando dados atuais..." -ForegroundColor Gray
$dbDist = "$distDir\orcamentos.db"
$dbRoot = "$projectDir\orcamentos.db"

if (Test-Path $dbDist) {
    # Se o banco da dist for mais novo, ele é a nossa fonte de verdade atual
    $timeDist = (Get-Item $dbDist).LastWriteTime
    $timeRoot = (Get-Item $dbRoot).LastWriteTime
    
    if ($timeDist -gt $timeRoot) {
        Write-Host "[!] Dados novos detectados na pasta dist. Sincronizando com a raiz..." -ForegroundColor Yellow
        Copy-Item $dbDist $dbRoot -Force
    }
}

# 1. Validação de Dependências
Write-Host "Verificando dependências..." -ForegroundColor Gray
$deps = @("customtkinter", "fpdf", "pyinstaller")
foreach ($dep in $deps) {
    if (-not (python -m pip show $dep)) {
        python -m pip install $dep
    }
}

# 2. Limpeza Controlada (Não apaga a dist inteira se houver erro)
Write-Host "Limpando diretórios temporários..." -ForegroundColor Gray
if (Test-Path "$projectDir\build") { Remove-Item -Recurse -Force "$projectDir\build" }
# Não removemos a dist agora para evitar perda se o build falhar

# 3. Execução do PyInstaller
Write-Host "Compilando executável (PyInstaller)..." -ForegroundColor Yellow
Set-Location -Path $projectDir
python -m PyInstaller --noconfirm "EletroArte.spec"

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n[!] ERRO: Falha ao gerar o executável. Seus dados estão seguros na raiz." -ForegroundColor Red
    exit 1
}

# 3.5 Sincronização Final de Ativos, Configurações e Scripts
Write-Host "Atualizando arquivos de dados e ativos na pasta dist..." -ForegroundColor Green
Copy-Item $dbRoot $dbDist -Force
if (Test-Path "$projectDir\Logo.png") { Copy-Item "$projectDir\Logo.png" "$distDir\Logo.png" -Force }
if (Test-Path "$projectDir\icone_EletroArte.ico") { Copy-Item "$projectDir\icone_EletroArte.ico" "$distDir\icone_EletroArte.ico" -Force }
if (Test-Path "$projectDir\db_config.json") { Copy-Item "$projectDir\db_config.json" "$distDir\db_config.json" -Force }
if (Test-Path "$projectDir\Wallet_EletroArte") { Copy-Item "$projectDir\Wallet_EletroArte" "$distDir\Wallet_EletroArte" -Recurse -Force }
if (Test-Path "$projectDir\Instalar_Atalho.bat") { Copy-Item "$projectDir\Instalar_Atalho.bat" "$distDir\Instalar_Atalho.bat" -Force }
if (Test-Path "$projectDir\LEIA-ME_INSTALACAO.txt") { Copy-Item "$projectDir\LEIA-ME_INSTALACAO.txt" "$distDir\LEIA-ME_INSTALACAO.txt" -Force }

# Limpar logs antigos na pasta dist
if (Test-Path "$distDir\error.log") { Remove-Item -Force "$distDir\error.log" }

# 4. Configuração de Atalho na Máquina Atual
Write-Host "Configurando atalho na Área de Trabalho local..." -ForegroundColor Green
try {
    $WshShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut($shortcutPath)
    $Shortcut.TargetPath = $exePath
    $Shortcut.WorkingDirectory = $distDir
    $Shortcut.IconLocation = "$distDir\icone_EletroArte.ico"
    $Shortcut.Save()
} catch {}

# 5. Criação do Pacote Portátil de Instalação para Outra Máquina (ZIP)
Write-Host "Gerando pacote ZIP para instalação em outra máquina..." -ForegroundColor Yellow
$zipOutput = Join-Path $projectDir "EletroArte_Instalacao_Outra_Maquina.zip"
if (Test-Path $zipOutput) { Remove-Item -Force $zipOutput }

try {
    # Compacta todos os arquivos necessários da pasta dist
    Compress-Archive -Path "$distDir\*" -DestinationPath $zipOutput -Force
    Write-Host "[✓] Pacote ZIP gerado com sucesso: EletroArte_Instalacao_Outra_Maquina.zip" -ForegroundColor Green
} catch {
    Write-Host "[!] Aviso: Não foi possível gerar o ZIP automaticamente: $_" -ForegroundColor Yellow
}

Write-Host "`n=== PROCESSO CONCLUÍDO COM SUCESSO ===" -ForegroundColor Cyan
Write-Host "Executável gerado em: dist\EletroArte.exe"
Write-Host "Pacote para outra máquina gerado em: EletroArte_Instalacao_Outra_Maquina.zip`n"
