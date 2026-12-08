#!/bin/sh
# so no Mac (macOS 15.4+ com Apple Silicon): compila o interpolador de quadros da Apple (VTFrameProcessor)
cd "$(dirname "$0")" && clang -fobjc-arc -O2 interp.m -framework Foundation -framework AVFoundation -framework VideoToolbox \
  -framework CoreVideo -framework CoreMedia -o interp && echo "interp ok"
