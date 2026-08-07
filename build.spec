# -*- mode: python ; coding: utf-8 -*-
"""Spec do PyInstaller para gerar o executavel do SPX Monitoramento.

Uso:
    pyinstaller build.spec

O RapidOCR (rapidocr_onnxruntime) carrega modelos .onnx e um config.yaml que
ficam dentro do proprio pacote pip; o PyInstaller nao inclui esses arquivos
de dados automaticamente, entao eles sao coletados explicitamente abaixo.
Sem isso o executavel abre, mas quebra na primeira tentativa de OCR.
"""
from PyInstaller.utils.hooks import collect_data_files

datas = collect_data_files("rapidocr_onnxruntime")

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="SPX_Monitoramento",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
