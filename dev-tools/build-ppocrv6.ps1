# 在独立目录组装 Windows x64 便携版。需要 uv、Python 3.13 和 Windows tar。
param(
    [Parameter(Mandatory)] [string]$BaseDirectory,
    [switch]$AllModels
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$version = (Get-Content "$root/UmiOCR-data/about.json" -Raw | ConvertFrom-Json).version
$target = Join-Path $root ("release/Umi-OCR_v{0}.{1}.{2}_win64" -f $version.major,$version.minor,$version.patch)
if (Test-Path -LiteralPath $target) { throw "输出目录已存在，请先移走 $target" }
$data = Join-Path $target 'UmiOCR-data'
$plugin = Join-Path $data 'plugins/PP_OCRv6'
$engine = Join-Path $plugin 'engine'
$base = (Resolve-Path -LiteralPath $BaseDirectory).Path
New-Item -ItemType Directory -Path $data | Out-Null
Copy-Item -LiteralPath "$base/Umi-OCR.exe" -Destination $target
foreach ($name in 'runtime','site-packages') {
    Copy-Item -LiteralPath "$base/UmiOCR-data/$name" -Destination $data -Recurse
}
Copy-Item "$root/UmiOCR-data/main.py","$root/UmiOCR-data/about.json" $data
foreach ($dir in 'py_src','qt_res','i18n') {
    Copy-Item "$root/UmiOCR-data/$dir" $data -Recurse -Force
}
New-Item -ItemType Directory -Path $engine -Force | Out-Null
Copy-Item "$root/UmiOCR-data/plugins/PP_OCRv6/*.py","$root/UmiOCR-data/plugins/PP_OCRv6/*.json" $plugin
$zip = Join-Path $root 'Temp/python-3.13.9-embed-amd64.zip'
New-Item -ItemType Directory -Path "$root/Temp" -Force | Out-Null
$url = 'https://www.python.org/ftp/python/3.13.9/python-3.13.9-embed-amd64.zip'
$mdm = 'D:\APP\Mister Download Manager\misterdownloadmanager-cli.exe'
if (!(Test-Path -LiteralPath $zip)) {
    if (Test-Path -LiteralPath $mdm) { & $mdm get $url -o $zip }
    else { Invoke-WebRequest -Uri $url -OutFile $zip }
}
if ((Get-FileHash $zip).Hash -ne '91D828C2DA3A029B41699E918674A0CB379C02CF20DAB9C501306885F837402A') {
    throw 'Python 嵌入包校验失败'
}
tar -xf $zip -C $engine
if ($LASTEXITCODE -ne 0) { throw 'Python 嵌入包解压失败' }
Add-Content "$engine/python313._pth" 'Lib/site-packages' -Encoding ascii
uv pip install --index-url https://pypi.org/simple --python 3.13 --target "$engine/Lib/site-packages" 'onnxruntime-directml==1.24.4' 'opencv-python-headless==5.1.0.95' 'pyclipper==1.4.0'
if ($LASTEXITCODE -ne 0) { throw '引擎安装失败' }
if ($AllModels) {
    $cached = Join-Path $base 'UmiOCR-data/plugins/PP_OCRv6/models'
    if (Test-Path -LiteralPath $cached) {
        New-Item -ItemType Directory -Path "$plugin/models" -Force | Out-Null
        foreach ($task in 'det','rec') {
            foreach ($size in 'tiny','small','medium') {
                $file = Join-Path $cached "PP-OCRv6_${task}_${size}.onnx"
                if (Test-Path -LiteralPath $file) { Copy-Item -LiteralPath $file -Destination "$plugin/models" }
            }
        }
    }
    & "$data/runtime/python.exe" -B -c "import sys; sys.path.insert(0,sys.argv[1]); from PP_OCRv6.models import prepare; [prepare({'model':s},print,download=True) for s in ('tiny','small','medium')]" "$data/plugins"
    if ($LASTEXITCODE -ne 0) { throw '模型下载失败' }
}
Write-Output "$target/Umi-OCR.exe"
