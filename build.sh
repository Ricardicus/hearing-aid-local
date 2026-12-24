#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [ ! -d .whisper ]; then
  git clone --depth 1 --branch v1.7.6 https://github.com/ggml-org/whisper.cpp.git .whisper
fi
model() {
  if [ ! -f "$1" ]; then
    curl -fsSL --retry 2 -o "$1.part" "$2"
    echo "$3  $1.part" | shasum -a 256 -c -
    mv "$1.part" "$1"
  fi
}
model kb-small.bin https://huggingface.co/KBLab/kb-whisper-small/resolve/3564d61a42fc210ceaa55a22a96dd64478959c78/ggml-model-q5_0.bin 6768836a51abc902e420c613153e6d418c90ea2774e913274d02ab23170225b7
model silero.bin https://huggingface.co/ggml-org/whisper-vad/resolve/main/ggml-silero-v5.1.2.bin 29940d98d42b91fbd05ce489f3ecf7c72f0a42f027e4875919a28fb4c04ea2cf
cmake -S .whisper -B .build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DWHISPER_BUILD_TESTS=OFF -DGGML_METAL_EMBED_LIBRARY=ON
cmake --build .build --target whisper -j6
cd .build
c++ -dynamiclib -std=c++17 -O3 -I../.whisper/include -I../.whisper/ggml/include ../speech.cpp src/libwhisper.a ggml/src/{libggml.a,libggml-cpu.a,ggml-blas/libggml-blas.a,ggml-metal/libggml-metal.a,libggml-base.a} -framework Accelerate -framework Foundation -framework Metal -framework MetalKit -o ../speech.dylib
