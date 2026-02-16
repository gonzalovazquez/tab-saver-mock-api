#!/usr/bin/env python3
"""
Tab Manager iOS & macOS Icon Generator
Converts SVG master icon to all required Apple platform sizes
Based on Apple's official icon size requirements
"""

import os
import subprocess


class IconGenerator:
    """Generate app icons from SVG master file"""

    # All required icon sizes (width, height, scale, name, usage)
    ICON_SIZES = [
        # iOS - App Icon (iPhone & iPad)
        (1024, 1024, "1x", "app_icon_1024", "iOS App Store"),
        (180, 180, "3x", "app_icon_180", "iPhone Home Screen (3x)"),
        (120, 120, "2x", "app_icon_120", "iPhone Home Screen (2x)"),
        (167, 167, "2x", "app_icon_167", "iPad Pro Settings (2x)"),
        (152, 152, "2x", "app_icon_152", "iPad Settings (2x)"),
        (87, 87, "3x", "app_icon_87", "iPhone Settings (3x)"),
        (58, 58, "2x", "app_icon_58", "iPhone Settings (2x)"),
        (40, 40, "2x", "app_icon_40", "Notification (2x)"),
        (29, 29, "1x", "app_icon_29", "Settings (1x)"),
        # iOS - Spotlight & Other
        (120, 120, "2x", "app_icon_spotlight_120", "Spotlight (2x)"),
        (80, 80, "2x", "app_icon_spotlight_80", "Spotlight (2x)"),
        (40, 40, "1x", "app_icon_spotlight_40", "Spotlight (1x)"),
        # macOS
        (512, 512, "2x", "app_icon_512_2x", "macOS 512pt (2x)"),
        (512, 512, "1x", "app_icon_512", "macOS 512pt (1x)"),
        (256, 256, "2x", "app_icon_256_2x", "macOS 256pt (2x)"),
        (256, 256, "1x", "app_icon_256", "macOS 256pt (1x)"),
        (128, 128, "2x", "app_icon_128_2x", "macOS 128pt (2x)"),
        (128, 128, "1x", "app_icon_128", "macOS 128pt (1x)"),
        (64, 64, "1x", "app_icon_64", "macOS 64pt (1x)"),
        (32, 32, "2x", "app_icon_32_2x", "macOS 32pt (2x)"),
        (32, 32, "1x", "app_icon_32", "macOS 32pt (1x)"),
        (16, 16, "2x", "app_icon_16_2x", "macOS 16pt (2x)"),
        (16, 16, "1x", "app_icon_16", "macOS 16pt (1x)"),
    ]

    def __init__(self, svg_file: str = "app_icon_1024.svg"):
        self.svg_file = svg_file
        self.success_count = 0
        self.failed_icons = []

    def convert_with_imagemagick(self, size: int, output_name: str) -> bool:
        """Convert SVG to PNG using ImageMagick"""
        png_file = f"{output_name}.png"

        cmd = [
            "convert",
            "-density",
            "200",
            "-resize",
            f"{size}x{size}",
            "-background",
            "none",
            "-gravity",
            "center",
            "-extent",
            f"{size}x{size}",
            self.svg_file,
            png_file,
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError:
            return False
        except FileNotFoundError:
            return None  # ImageMagick not installed

    def convert_with_cairosvg(self, size: int, output_name: str) -> bool:
        """Convert SVG to PNG using cairosvg"""
        try:
            import cairosvg
            from PIL import Image
        except ImportError:
            return None  # cairosvg/pillow not installed

        png_file = f"{output_name}.png"

        try:
            cairosvg.svg2png(
                url=self.svg_file,
                write_to=png_file,
                output_width=size,
                output_height=size,
            )

            # Verify
            img = Image.open(png_file)
            return img.size == (size, size)

        except Exception:
            return False

    def generate_all(self) -> bool:
        """Generate all required icon sizes"""
        print("=" * 70)
        print("Tab Manager Icon Generator - iOS & macOS")
        print("=" * 70)

        if not os.path.exists(self.svg_file):
            print(f"\n✗ {self.svg_file} not found!")
            return False

        print(f"\nConverting {self.svg_file} to all required sizes...")
        print(f"Total icons to generate: {len(self.ICON_SIZES)}\n")

        # Try ImageMagick first
        print("Method 1: Attempting ImageMagick...")
        for width, height, scale, name, usage in self.ICON_SIZES:
            result = self.convert_with_imagemagick(width, name)

            if result is True:
                print(f"  ✓ {name:30} ({width}×{height} - {scale:2} - {usage})")
                self.success_count += 1
            elif result is False:
                self.failed_icons.append((name, width, height, usage))
                print(f"  ✗ {name:30} ({width}×{height} - Failed)")
            else:
                # ImageMagick not installed
                break

        # If ImageMagick failed or not installed, try cairosvg
        if self.success_count == 0:
            print("\nMethod 2: Attempting cairosvg...")
            self.success_count = 0
            self.failed_icons = []

            for width, height, scale, name, usage in self.ICON_SIZES:
                result = self.convert_with_cairosvg(width, name)

                if result is True:
                    print(f"  ✓ {name:30} ({width}×{height} - {scale:2} - {usage})")
                    self.success_count += 1
                elif result is False:
                    self.failed_icons.append((name, width, height, usage))
                    print(f"  ✗ {name:30} ({width}×{height} - Failed)")
                else:
                    # cairosvg not installed
                    break

        print("\n" + "=" * 70)
        self._print_results()
        print("=" * 70)

        return self.success_count == len(self.ICON_SIZES)

    def _print_results(self):
        """Print generation results"""
        total = len(self.ICON_SIZES)

        if self.success_count == total:
            print(f"\n✓ SUCCESS: All {total} icons generated!")
            print("\nNext steps:")
            print("  1. Open Xcode → Assets.xcassets")
            print("  2. Create new App Icon Set")
            print("  3. Drag each PNG into corresponding slot")
            print("  4. Verify all slots are filled (green checkmarks)")
            print("  5. Test on Simulator and physical device")
            return True

        elif self.success_count > 0:
            print(f"\n⚠ PARTIAL: {self.success_count}/{total} icons generated")
            print(f"\nFailed icons ({len(self.failed_icons)}):")
            for name, width, height, usage in self.failed_icons:
                print(f"  - {name} ({width}×{height}) - {usage}")
            return False

        else:
            print("\n✗ FAILED: No icons generated")
            print("\nTroubleshooting:")
            print("  1. Install ImageMagick: brew install imagemagick")
            print("  2. Or install cairosvg: uv add cairosvg pillow")
            print("  3. Verify app_icon_1024.svg is in current directory")
            return False


def main():
    """Main entry point"""
    import sys

    generator = IconGenerator()
    success = generator.generate_all()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
