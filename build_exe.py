"""
PyInstaller build script for FreeSpeech2Text.
Creates a portable Windows executable.
"""

import PyInstaller.__main__
import sys
import os
from pathlib import Path


def build_exe():
    """Build the Windows executable using PyInstaller."""

    print("=" * 60)
    print("FreeSpeech2Text - Build Script")
    print("=" * 60)

    # Build configuration
    app_name = 'FreeSpeech2Text'
    main_script = 'src/main.py'
    icon_path = 'src/resources/icon.ico' if Path('src/resources/icon.ico').exists() else None

    # PyInstaller arguments
    args = [
        main_script,
        f'--name={app_name}',
        '--onedir',  # Create a folder with exe + dependencies
        '--windowed',  # No console window
        '--noconfirm',  # Overwrite output directory without confirmation

        # Add data files
        '--add-data=config.yaml;.',

        # Hidden imports (NeMo and dependencies)
        '--collect-all=nemo_toolkit',
        '--collect-all=omegaconf',
        '--collect-all=hydra',
        '--collect-all=pytorch_lightning',

        # Common NeMo hidden imports
        '--hidden-import=sklearn.utils._cython_blas',
        '--hidden-import=sklearn.neighbors.typedefs',
        '--hidden-import=sklearn.neighbors.quad_tree',
        '--hidden-import=sklearn.tree._utils',
        '--hidden-import=nemo.collections.asr',
        '--hidden-import=nemo.collections.common',

        # Audio libraries
        '--hidden-import=sounddevice',
        '--hidden-import=soundfile',
        '--hidden-import=_soundfile_data',

        # Kivy dependencies
        '--hidden-import=kivy.core.window.window_sdl2',
        '--hidden-import=kivy.graphics.cgl_backend.cgl_sdl2',

        # Exclude unnecessary packages to reduce size
        '--exclude-module=matplotlib',
        '--exclude-module=tkinter',
        '--exclude-module=jupyter',
        '--exclude-module=notebook',
    ]

    # Add icon if available
    if icon_path:
        args.append(f'--icon={icon_path}')
        print(f"Using icon: {icon_path}")
    else:
        print("Warning: No icon found at src/resources/icon.ico")

    print("\nStarting PyInstaller build...")
    print("This may take several minutes...\n")

    try:
        # Run PyInstaller
        PyInstaller.__main__.run(args)

        print("\n" + "=" * 60)
        print("[OK] Build completed successfully!")
        print("=" * 60)
        print(f"\nExecutable location: dist/{app_name}/{app_name}.exe")
        print("\nTo test the build:")
        print(f"  cd dist/{app_name}")
        print(f"  {app_name}.exe")
        print("\nNote: On first run, the app will download the ~800MB AI model.")

        return 0

    except Exception as e:
        print("\n" + "=" * 60)
        print("[ERROR] Build failed!")
        print("=" * 60)
        print(f"\nError: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(build_exe())
