# Building CurvePDF

Guide for building distributable versions of CurvePDF.

## Windows Executable (.exe)

### Prerequisites

1. Install PyInstaller:
```bash
pip install pyinstaller
```

2. Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Build Process

Run the build script:

```bash
python scripts/build_exe.py
```

This will create `dist/CurvePDF.exe`.

### Manual Build (Alternative)

```bash
pyinstaller --name=CurvePDF --onefile --windowed src/main.py
```

### Testing the Executable

```bash
# GUI mode
dist\CurvePDF.exe

# CLI mode
dist\CurvePDF.exe input.pdf output.pdf
```

### Distribution Notes

**Important**: The executable requires Ghostscript to be installed on the target system.

Users must:
1. Install Ghostscript from https://www.ghostscript.com/download/gsdnld.html
2. Ensure `gs` command is in their PATH

To check if Ghostscript is available:
```bash
gs --version
```

### Bundling Ghostscript (Advanced)

For a fully standalone distribution, you can bundle Ghostscript:

1. Download Ghostscript portable version
2. Include it in the PyInstaller build:
```python
--add-binary="path/to/gs.exe;."
```
3. Update `GhostscriptAdapter` to look for bundled gs.exe

## Linux Build

```bash
pyinstaller --onefile --name=curvepdf src/main.py
```

Output: `dist/curvepdf`

## macOS Build

```bash
pyinstaller --onefile --windowed --name=CurvePDF src/main.py
```

Output: `dist/CurvePDF.app`

## Troubleshooting

### "Module not found" errors

Add hidden imports to PyInstaller:
```bash
--hidden-import=module_name
```

### Executable is too large

Use UPX compression:
```bash
pip install pyinstaller[upx]
pyinstaller --upx-dir=/path/to/upx ...
```

### GUI doesn't appear

Remove `--windowed` flag to see console errors:
```bash
pyinstaller --onefile src/main.py
```

## Size Optimization

Current build size: ~15-25 MB (depending on dependencies)

To reduce:
1. Use `--exclude-module` for unused packages
2. Enable UPX compression
3. Use virtual environment with minimal dependencies

## Continuous Integration

For automated builds, see `.github/workflows/build.yml` (if configured).
