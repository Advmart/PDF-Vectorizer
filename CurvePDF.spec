# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src\\main.py'],
    pathex=[],
    binaries=[
        ('third_party/ghostscript/bin/gswin64c.exe', 'ghostscript/bin'),
        ('third_party/ghostscript/bin/gswin64.exe', 'ghostscript/bin'),
        ('third_party/ghostscript/bin/gsdll64.dll', 'ghostscript/bin'),
        ('third_party/ghostscript/bin/gsdll64.lib', 'ghostscript/bin'),
    ],
    datas=[
        ('src', 'src'),
        ('third_party/ghostscript/lib', 'ghostscript/lib')
    ],
    hiddenimports=[
        'tkinter',
        'PIL._tkinter_finder',
        'fitz',
        'src.domain.models.job',
        'src.domain.models.pdf',
        'src.domain.services.outline_service',
        'src.domain.services.merge_service',
        'src.domain.services.split_service',
        'src.domain.services.reorder_service',
        'src.application.use_cases.outline_pdf',
        'src.application.use_cases.merge_pdf',
        'src.application.use_cases.split_pdf',
        'src.application.use_cases.reorder_pdf',
        'src.infrastructure.ghostscript.adapter',
        'src.infrastructure.pypdf.adapter',
        'src.presentation.gui.pdf_thumbnail',
        'src.presentation.gui.thumbnail_view'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='CurvePDF',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='NONE',
)
