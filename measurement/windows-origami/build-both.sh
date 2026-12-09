#!/usr/bin/env bash
# Construye los DOS binarios con el mismo toolchain, el mismo arnés y la misma
# variante de ISA.   ./build-both.sh <znver5|avx512|znver3> [u32|i64]
#
# El tipo de clave es un binario aparte, no un flag de ejecución: Origami fija
# `Itemtype` y toda su tabla de tuning desde -DKEY_TYPE en tiempo de compilación
# (config.h), así que un solo ejecutable no puede cubrir varios tipos. El arnés
# sigue a Origami vía BENCH_ITEM para que los dos lados ordenen lo mismo.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
X="${XWIN:-$HOME/.local/share/xwin}"; P="${PVSM_SRC:-$HOME/Proyectos/PVSM}"
OG="${OG_SRC:-$HOME/Proyectos/origami-sort}"
MODE="${1:-znver5}"
KT="${2:-u32}"

case "$MODE" in
  znver5) ARCH=(-march=znver5 -mprefer-vector-width=512); REG=3 ;;
  avx512) ARCH=(-mavx512f -mavx512bw -mavx512dq -mavx512vl -mprefer-vector-width=512); REG=3 ;;
  znver3) ARCH=(-march=znver3); REG=2 ;;
  *) echo "modo desconocido: $MODE" >&2; exit 2 ;;
esac

# KEY_TYPE de Origami: 0 = ui (u32), 1 = i64. El 2 (KeyValue<i64,i64>) queda
# fuera: PVSM ordena claves, no pares clave-valor, y compararlos no diría nada.
case "$KT" in
  u32) KEY=0; ITEM='std::uint32_t' ;;
  i64) KEY=1; ITEM='std::int64_t'  ;;
  *) echo "tipo de clave desconocido: $KT (u32|i64)" >&2; exit 2 ;;
esac

# CRT: /MT enlaza el runtime estaticamente y deja los .exe sin depender del
# redistribuible de VC++ (nada que instalar en la maquina destino); /MD lo enlaza
# dinamico y entonces importan MSVCP140.dll y VCRUNTIME140.dll, que NO vienen en
# un Windows Server limpio.
#
# El CRT del ejecutable y el de sus dependencias tienen que coincidir, asi que
# cada variante tiene su propio arbol de instalacion: inst/ para /MD, inst-mt/
# para /MT. Se construyen con los cmake del README pasando -DWIN_CRT=<crt>.
CRT="${CRT:-/MT}"
case "$CRT" in
  /MT) INST="$HERE/inst-mt" ;;
  /MD) INST="$HERE/inst" ;;
  *) echo "CRT desconocido: $CRT (/MT|/MD)" >&2; exit 2 ;;
esac
[ -d "$INST/lib" ] || { echo "faltan las dependencias para $CRT en $INST" >&2; exit 2; }
COMMON=(--target=x86_64-pc-windows-msvc /O2 /Oi /EHsc "$CRT" /GS- /w
        /DNDEBUG /D_CRT_SECURE_NO_WARNINGS "/DPVSM_BUILD_TAG=\"$MODE\""
        "${ARCH[@]/#/\/clang:}"
        /imsvc "$X/crt/include" /imsvc "$X/sdk/include/ucrt"
        /imsvc "$X/sdk/include/um" /imsvc "$X/sdk/include/shared")
LINK=(-fuse-ld=lld /link /libpath:"$INST/lib"
      /libpath:"$X/crt/lib/x86_64" /libpath:"$X/sdk/lib/ucrt/x86_64" /libpath:"$X/sdk/lib/um/x86_64")

clang-cl "${COMMON[@]}" /std:c++20 -openmp "/DBENCH_ITEM=$ITEM" \
  /I "$HERE" /I "$P/single_include" /I "$INST/include" \
  "$HERE/pvsm_win_bench.cpp" /Fe:"$HERE/pvsm-$MODE-$KT.exe" \
  "${LINK[@]}" hwy.lib hwy_contrib.lib cpuinfo.lib libomp.lib

# El bench de Origami NO recibe BENCH_ITEM: lo deriva de Itemtype, que sale de
# KEY_TYPE. Pasarselo seria darle dos fuentes de verdad al mismo tipo.
clang-cl "${COMMON[@]}" /std:c++17 /clang:-Wno-register \
  "/DREG_TYPE=$REG" "/DKEY_TYPE=$KEY" \
  /I "$HERE" /I "$HERE/inc" /I "$OG/shim" \
  "$HERE/origami_win_bench.cpp" /Fe:"$HERE/origami-$MODE-$KT.exe" \
  "${LINK[@]}"

cp -f "$INST/bin/libomp.dll" "$HERE/" 2>/dev/null || cp -f "$INST/lib/libomp.dll" "$HERE/"
echo "-> pvsm-$MODE-$KT.exe  origami-$MODE-$KT.exe  (+ libomp.dll)"
