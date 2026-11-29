# Fase 9.6 — Preparación del perímetro y configuración privada

Ejecutar el bloque en PowerShell 7 **dentro de una VM Windows desechable** con OpenViking, Ollama y los modelos ya disponibles. Desde el hipervisor, desconectar o retirar todos los adaptadores virtuales y deshabilitar carpetas compartidas, redirección de unidades y sesión mejorada. Usar una cuenta local dedicada sin privilegios. La comprobación del invitado complementa el aislamiento impuesto por el hipervisor.

El bloque valida el perímetro, comprueba Ollama y crea la configuración con ACL restringidas. Termina antes del arranque porque el servidor estándar 0.5.6 inicializa MCP. La fase requiere un arranque soportado con MCP deshabilitado o una decisión explícita sobre ese componente antes de verificar los controles HTTP y entre cuentas.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'Se requiere PowerShell 7.' }

    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Usar la cuenta dedicada sin elevación.'
    }
    $attested = Read-Host 'Escriba AISLADA tras confirmar en el hipervisor que la VM carece de red externa y unidades compartidas'
    if ($attested -cne 'AISLADA') { throw 'Perímetro sin confirmar.' }
    $external = @([Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces() |
        Where-Object {
            $_.NetworkInterfaceType -ne 'Loopback' -and $_.OperationalStatus -eq 'Up'
        })
    if ($external.Count -ne 0) { throw 'Existe una interfaz activa fuera de loopback.' }
    $defaultRoutes = @(Get-NetRoute -ErrorAction Stop |
        Where-Object DestinationPrefix -in '0.0.0.0/0', '::/0')
    if ($defaultRoutes.Count -ne 0) { throw 'Existe una ruta por defecto.' }

    $ollama = Invoke-RestMethod 'http://127.0.0.1:11434/api/tags' -NoProxy -TimeoutSec 5
    $modelNames = @($ollama.models | ForEach-Object name)
    foreach ($model in 'bge-m3:latest', 'qwen3.5:4b') {
        if ($model -notin $modelNames) { throw 'Falta un modelo preexistente del piloto.' }
    }
    $listeners = @(Get-NetTCPConnection -State Listen -ErrorAction Stop |
        Where-Object LocalPort -eq 11434)
    if (!$listeners.Count -or @($listeners |
        Where-Object LocalAddress -notin '127.0.0.1','::1').Count) {
        throw 'La escucha de Ollama no está limitada a loopback.'
    }
    if (@(Get-NetTCPConnection -State Listen -ErrorAction Stop |
        Where-Object LocalPort -eq 1933).Count) { throw 'Puerto 1933 ocupado.' }

    $lab = Join-Path $env:LOCALAPPDATA 'AgentHub\labs\openviking'
    if (!(Test-Path -LiteralPath (Join-Path $lab '.venv\Scripts\openviking-server.exe') -PathType Leaf)) {
        throw 'Falta el runtime preexistente.'
    }

    $parent = Get-Item -LiteralPath $env:LOCALAPPDATA
    for ($item = $parent; $null -ne $item; $item = $item.Parent) {
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw 'Un ancestro del directorio temporal es un reparse point.'
        }
    }
    $pilot = Join-Path $parent.FullName ('AgentHub-pilot-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $pilot | Out-Null
    $allowed = @($identity.User.Value, 'S-1-5-18', 'S-1-5-32-544')
    $acl = Get-Acl -LiteralPath $pilot
    $acl.SetAccessRuleProtection($true, $false)
    foreach ($rule in @($acl.Access)) { $acl.RemoveAccessRuleSpecific($rule) }
    foreach ($sid in $allowed) {
        $rule = [Security.AccessControl.FileSystemAccessRule]::new(
            [Security.Principal.SecurityIdentifier]::new($sid), 'FullControl',
            'ContainerInherit,ObjectInherit', 'None', 'Allow')
        $acl.AddAccessRule($rule)
    }
    Set-Acl -LiteralPath $pilot -AclObject $acl
    $check = Get-Acl -LiteralPath $pilot
    $rules = @($check.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier]))
    if (!$check.AreAccessRulesProtected -or $rules.Count -ne 3 -or
        @($rules | Where-Object {
            $_.IdentityReference.Value -notin $allowed -or $_.AccessControlType -ne 'Allow'
        }).Count) { throw 'ACL del piloto fuera de política.' }

    $template = Get-Content -Raw -LiteralPath (Join-Path $lab 'ov.conf') | ConvertFrom-Json -AsHashtable
    foreach ($base in $template.vlm.api_base, $template.embedding.dense.api_base) {
        $uri = [uri]$base
        if ($uri.Scheme -ne 'http' -or $uri.Host -ne '127.0.0.1' -or $uri.Port -ne 11434 -or $uri.UserInfo) {
            throw 'Endpoint de modelo no permitido.'
        }
    }
    $rootKey = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
    try {
        $config = @{
            server = @{host='127.0.0.1'; port=1933; auth_mode='api_key'; root_api_key=$rootKey}
            vlm = @{
                provider=$template.vlm.provider; model=$template.vlm.model
                api_base=$template.vlm.api_base; api_key='ollama'
            }
            embedding = @{dense = @{
                provider=$template.embedding.dense.provider; model=$template.embedding.dense.model
                api_base=$template.embedding.dense.api_base; dimension=1024
            }}
            storage = @{
                workspace=(Join-Path $pilot 'storage')
                vectordb=@{backend='local'; name='pilot'}
                agfs=@{backend='local'}
            }
            telemetry = @{enabled=$false}
        }
        $config | ConvertTo-Json -Depth 8 |
            Set-Content -LiteralPath (Join-Path $pilot 'ov.conf') -Encoding utf8NoBOM
    } finally {
        $rootKey = $null
        $config = $null
    }
    Write-Output 'Perímetro y ACL de preparación comprobados. Configuración privada creada en:'
    Write-Output $pilot
    Write-Output 'Servicio detenido. Quedan por aprobar el arranque sin MCP y los controles HTTP del protocolo.'
}
```

Cuando exista un arranque permitido, pasar explícitamente la configuración y limitar las variables del hijo según el protocolo, incluido `LITELLM_LOCAL_MODEL_COST_MAP=True`. Completar autenticación positiva y negativa y aislamiento en ambos sentidos con las dos cuentas sintéticas. El código anterior prepara condiciones previas y quedó sin ejecutar en esta sesión.
