# Pixel art para Godot

El tipo `godot` instala esta capacidad y su demo con el perfil MCP `minimal` por defecto. Desde el Hub, ejecuta `python scripts/hub.py new --name dungeon-architect --kind godot`. Los proyectos existentes con `project.godot` en la raíz reciben la herramienta al instalar o actualizar el Hub. Ejecuta los comandos desde la raíz del proyecto.

El demo gestionado se encuentra en `tools/pixel-art/demo`. Usa la copia de trabajo de los comandos siguientes para editar cuadrículas o regenerar PNG y mantener limpio el manifiesto de instalación. El archivo `project.godot` del demo sirve para la prueba de importación.

## Preparación local en Windows

Se verificaron CPython 3.13.15 y Pillow 13.0.0. Pillow requiere Python 3.11 o superior y usa licencia MIT-CMU. [Distribución de Pillow](https://pypi.org/project/pillow/13.0.0/).

```powershell
$w = 'workspaces/pixel-art'
$d = "$w/demo"
$cli = 'tools/pixel-art/sprites.py'
New-Item -ItemType Directory -Force $w | Out-Null
if (!(Test-Path $d)) { Copy-Item -Recurse 'tools/pixel-art/demo' $d }
python -m venv "$w/.venv"
$py = "$w/.venv/Scripts/python.exe"
& $py -m pip --isolated install --no-cache-dir --only-binary :all: -r tools/pixel-art/requirements.txt
& $py $cli doctor
```

`doctor` busca LibreSprite y Aseprite en PATH y consulta Pillow en el intérprete activo. Usa una ruta explícita para binarios portátiles. Se detectó Pillow 11.3.0 en el intérprete base. Los editores estaban ausentes de PATH y de la biblioteca Steam indicada.

## Generar, editar y validar

Edita las cuadrículas de texto en `demo/frames/`. Cada carácter corresponde a un color `#RRGGBBAA` de la paleta. El punto es transparente. Mantén todas las filas del mismo ancho.

```powershell
foreach ($i in '00','01','02','03') {
    & $py $cli render "$d/frames/$i.txt" --palette "$d/palette.json" --out "$w/frame-$i.png"
    if ($LASTEXITCODE) { throw "Falló render del fotograma $i" }
}
Copy-Item "$w/frame-00.png" "$d/creature.png"
& $py $cli pack "$w/frame-00.png" "$w/frame-01.png" "$w/frame-02.png" "$w/frame-03.png" --width 32 --height 32 --out "$d/creature-sheet.png"
if ($LASTEXITCODE) { throw 'Falló pack' }
& $py $cli validate "$d/creature.png" --width 32 --height 32
if ($LASTEXITCODE) { throw 'Sprite inválido' }
& $py $cli validate "$d/creature-sheet.png" --width 32 --height 32 --frames 4
if ($LASTEXITCODE) { throw 'Spritesheet inválida' }
```

La validación exige PNG estático RGBA, geometría exacta y píxeles transparentes y visibles en cada celda. `pack` monta una tira horizontal sin espaciado. `render` y `pack` reemplazan su salida tras escribir el PNG completo.

La criatura anfibia se dibujó para esta fase en las cuadrículas versionadas. Usa siete tintas más transparencia. Los cuatro fotogramas se leen de izquierda a derecha, con pivote central inferior (16, 32), sombra fija y un parpadeo. Usa 6 FPS en bucle y filtro `Nearest` en Godot.

## LibreSprite opcional

El ZIP oficial de LibreSprite 1.3 se dirige a Windows x86-64 y trae las DLL junto al ejecutable. Se probó en Windows de 64 bits. Los requisitos de MSYS2 y SDK corresponden a la compilación. LibreSprite usa GPL v2. [Distribución](https://github.com/LibreSprite/LibreSprite/releases/tag/v1.3) · [Licencia](https://github.com/LibreSprite/LibreSprite/blob/v1.3/LICENSE.txt) · [Requisitos de compilación](https://github.com/LibreSprite/LibreSprite/blob/v1.3/INSTALL.md).

Descarga `libresprite-v1.3-windows-x86_64.zip`, verifica con `Get-FileHash <zip> -Algorithm SHA256` y extrae en `workspaces/pixel-art/libresprite-v1.3`. Conserva juntos el ejecutable, sus DLL y los datos. El SHA-256 comprobado coincide con el de la [API oficial](https://api.github.com/repos/LibreSprite/LibreSprite/releases/tags/v1.3).

```text
8408d2f962121948e9fbee053756b5e1e7e88d6d645120574d13fca66d475874
```

```powershell
$ls = (Get-ChildItem "$w/libresprite-v1.3" -Recurse -Filter libresprite.exe | Select-Object -First 1).FullName
& $ls -b --version
& $ls -b --help
& $ls -b "$d/creature.png" --save-as "$w/creature.ase"
```

Versión y ayuda imprimieron texto y devolvieron 1. La exportación devolvió 1 sin diagnóstico ni archivo, también con SDL en modo dummy. El flujo verificado usa Pillow.

## Importar y cargar con Godot headless

Se usó Godot Steam 4.7.2.stable.steam.ed1daf0bf. Copia el ejecutable existente a un directorio distinto del proyecto y usa el marcador `._sc_` para aislar los datos del editor.

```powershell
$run = Join-Path (Resolve-Path $w) ('godot-' + [guid]::NewGuid().ToString('N'))
$engine = Join-Path $run 'engine'
$project = Join-Path $run 'project'
New-Item -ItemType Directory -Force "$engine/editor_data/app_userdata/Pixel Art Smoke Test", $project | Out-Null
Copy-Item "$d/project.godot", "$d/check_import.gd", "$d/creature.png", "$d/creature-sheet.png" $project
$steam = 'D:\SteamLibrary\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe'
Copy-Item $steam $engine
New-Item -ItemType File "$engine/._sc_" | Out-Null
$godot = Join-Path $engine (Split-Path $steam -Leaf)
$p = Start-Process -FilePath $godot -ArgumentList "--headless --path `"$project`" --import" -WindowStyle Hidden -Wait -PassThru
if ($p.ExitCode) { throw "Falló la importación ($($p.ExitCode))" }
$p = Start-Process -FilePath $godot -ArgumentList "--headless --path `"$project`" --script res://check_import.gd" -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$run/load.log" -RedirectStandardError "$run/load.err"
Get-Content "$run/load.log", "$run/load.err"
if ($p.ExitCode -or !(Select-String -Path "$run/load.log" -SimpleMatch 'PIXEL_ART_OK' -Quiet)) { throw 'Falló la carga de texturas' }
```

Los PNG de la copia de trabajo pueden trasladarse al proyecto Godot con independencia de la herramienta.
