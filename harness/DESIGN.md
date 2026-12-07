# harness/ — diseño del harness de benchmark de PVSM

Harness del paper. Mide cuánto tarda `PVSM::sort` (la biblioteca PVSM, obtenida por
FetchContent del tag `v0.1.0`: `../cmake/FetchPVSM.cmake`) frente a los baselines, sobre
entradas generadas con generadores conocidos y citados, en Linux, Windows y ARM. Un revisor
debería poder leer `main.cpp` de arriba abajo y saber qué se mide.

Los documentos `.knowledge/…` citados abajo están en el repo del paper (Paper-PVSM), no aquí.

- Por qué un harness propio y no PBBS, sort-research-rs, Google Benchmark o nanobench:
  `.knowledge/guidelines/harness-existentes.md`.
- Reglas metodológicas que implementa: `.knowledge/guidelines/metodologia-experimental.md`
  y `.knowledge/guidelines/suite-de-pruebas.md`.
- Plan de la campaña en la nube: `.knowledge/guidelines/plan-cloud.md` y
  `../scripts/cloud/bootstrap.sh`.

## 1. Archivos

```
harness/
  main.cpp              una celda (algoritmo, tipo, distribución, n, hilos) por proceso: genera,
                        calienta, mide R repeticiones, verifica cada una, escribe el CSV
  generators.hpp        8 distribuciones deterministas (hash de contador de PBBS) con su origen
  baselines.hpp         registro de adaptadores `void(T* in, T* out, size_t n)` + set_threads()
  timing.hpp            reloj monotónico, verificación (orden + huella del multiconjunto +
                        guardas), vaciado de cachés, mediana/IQR/mín
  report.hpp            metadatos de máquina y build; escritor del CSV crudo
  adapters/x86simdsort.cpp   x86-simd-sort; CMake lo compila dos veces (sin y con OpenMP)
  tests/pbbs_equivalence.cpp comprueba que generators.hpp reproduce PBBS bit a bit
  CMakeLists.txt        una opción por baseline; dependencias fijadas por commit y SHA-256;
                        PVSM por ../cmake/FetchPVSM.cmake (tag, o checkout local)
  scripts/run_matrix.py   corre una matriz pre-registrada: un proceso por celda, orden aleatorio
  scripts/machine_info.sh | .ps1   descripción de la máquina (Linux | Windows)
  protocol/matrix.txt   BORRADOR de la matriz confirmatoria (congelar antes de medir)
  protocol/smoke.txt    ¿compila, corre y verifica todo? (no es una medición)
  protocol/canary.txt   celda fija que se repite entre bloques para detectar deriva
  protocol/PREREGISTRATION.md   plantilla del pre-registro
../scripts/cloud/bootstrap.sh   instancia nueva → toolchain → build → STREAM → matriz → resultados
../results/<fecha>_<host>_<experimento>/   CSV crudos (+ .manifest.jsonl de cada corrida)
```

## 2. Flujo de `main` (pseudocódigo)

```
main(args):
  o = parse(args)                          # --algo --type --dist --n --threads --reps
                                           # --warmup --seed --flush-mb --csv | --list
  if o.list: imprimir registry<T>() para cada tipo; salir
  set_threads(o.threads)                   # OpenMP, PVSM::init(threads), TBB global_control,
                                           # PARLAY_NUM_THREADS; antes de que arranque
                                           # cualquier runtime
  run<T>(o) según o.type ∈ {u32,u64,i32,i64,f32,f64}

run<T>(o):
  algo = buscar o.algo en registry<T>()    # no existe para T → exit 3 ("unsupported")
  si algo es secuencial y o.threads ≠ 1 → error de uso
  master = generate(o.dist, o.seed, n)     # determinista, independiente de hilos y plataforma
  expected = fingerprint(master)           # (cuenta, Σ hash64(bits), ⊕ hash64(bits))
  in, out = GuardedBuffer(n)               # n + 64 guardas; se reservan y tocan AQUÍ

  one_rep():
    memcpy(in ← master)                    # fuera del timer
    flush_caches(o.flush_mb)               # 0 = corrida caliente
    cs0 = ru_nivcsw; t0 = steady_clock()
    algo.sort(in, out, n)                  # ← LO ÚNICO QUE SE CRONOMETRA
    t1 = steady_clock(); cs1 = ru_nivcsw
    r = algo.in_place ? in : out
    ok = is_sorted(r) ∧ fingerprint(r) = expected ∧ guardas intactas
    return (t1 − t0, cs1 − cs0, ok)

  repetir o.warmup veces: one_rep()        # sin registrar; si falla la verificación → exit 1
  reps = [one_rep() for r in 1..o.reps]
  meta = collect_meta()                    # host, CPU, SO, compilador, flags, sha256 de
                                           # PVSM.hpp, versiones (PVSM incl.), target de Highway
  por cada rep: escribir una fila CSV      # sin estimadores: cada repetición es un dato
  imprimir en stderr mediana, IQR, mín     # sólo para el humano
  exit 0 si todas verificaron, si no 1
```

`main.cpp` no conoce ningún baseline: sólo recorre el registro.

## 3. Qué se mide exactamente

| Decisión | Elección | Por qué |
|---|---|---|
| Ventana | sólo la llamada al adaptador | metodologia-experimental §7.1; PBBS cronometra sólo `run` |
| Reloj | `std::chrono::steady_clock` (monotónico; `static_assert`) | Hoefler R: reloj monotónico con resolución ≪ intervalo. Celda mínima recomendada: n ≥ 2^16 (≥ 100 µs) |
| Buffers | `in` y `out` reservados y rellenados con ceros antes de medir: páginas ya tocadas para todos | igualdad de trato; el first-touch no entra en ninguna medición |
| Out-of-place | PVSM escribe en `out` (pre-reservado). La variante `pvsm_inplace` reserva su propio buffer y copia de vuelta **dentro** del timer | declara la asimetría in-place/out-of-place (metodologia §7.2) con dos celdas, no con un flag del main |
| Entrada | una copia maestra, restaurada con `memcpy` antes de cada repetición | misma instancia para todos (Johnson, Suggestion 3) |
| Warm-up | `--warmup W` corridas completas no registradas (default 1), verificadas | metodologia §5.1; también calienta AVX-512 y los pools de hilos |
| Caliente / frío | caliente por defecto; `--flush-mb M` recorre M MiB antes de cada repetición | suite-de-pruebas (e): frío para n ≤ 10^5 |
| Interferencia | `ru_nivcsw` antes/después, por repetición (−1 en Windows) | metodologia §5.6 |
| Estimador | ninguno en el binario: el CSV guarda cada repetición | metodologia §4.7; el análisis decide (mediana + IC) |

## 4. Protocolo de ejecución (`scripts/run_matrix.py`)

- **Un proceso por celda.** Nada de un algoritmo puede contaminar la medición de otro
  (lección M2 del proyecto; nivel "proceso" de Kalibera & Jones).
- **Bloques aleatorizados.** `processes` rondas; en cada ronda cada celda corre una vez, en
  orden barajado con `Random(order_seed + ronda)`. La deriva lenta de la máquina afecta a
  todos por igual.
- **Semillas.** Todos los algoritmos de una ronda ordenan la misma entrada (`seed + ronda`);
  entre rondas cambia la instancia. La ronda 0 con `seed 0` es el flujo de PBBS.
- **Secuenciales con 1 hilo.** El runner lee `--list` y fuerza `threads = 1` a los algoritmos
  secuenciales.
- **Entorno.** `#@ launcher` (p. ej. `numactl --interleave=all`) y `#@ env` (p. ej.
  `OMP_PROC_BIND=spread`) forman parte de la matriz, así que quedan pre-registrados.
  `OMP_PROC_BIND` y `OMP_PLACES` se copian además en cada fila del CSV.
- **PVSM_\* del entorno.** PVSM ≥ 0.1.0 resuelve su `Profile` (hilos, cachés → el B
  automático) también desde variables `PVSM_*`. El runner las **quita** del entorno heredado
  (las lista en el manifiesto, `dropped_env`); sólo una línea `#@ env PVSM_…` de la matriz
  puede fijarlas. Además `set_threads` pasa `--threads` a `PVSM::init` como valor dado, que
  tiene prioridad sobre `PVSM_THREADS`.
- **Manifiesto.** `<out>.manifest.jsonl`: sha256 de la matriz y del binario, `--list`, núcleos,
  y por cada lanzamiento el comando, el estado (`ok`, `WRONG_OUTPUT`, `unsupported`, `exit_N`)
  y la duración. Un fallo no se omite: queda registrado y la celda cuenta como ∞ en el análisis.

Formato de la matriz: ver el docstring de `run_matrix.py` y `protocol/matrix.txt`. Cada línea
`algo tipo dist n hilos` admite listas con coma (producto cartesiano); `n` acepta `2^k` y
`1e6`; hilos acepta `phys`, `smt`, `half`.

## 5. Esquema del CSV (versión 2; una fila por repetición cronometrada)

| Columna | Contenido |
|---|---|
| `schema` | versión del esquema (2) |
| `run_id` | id del proceso (hash de pid y hora) |
| `utc_start` | hora UTC de inicio del proceso |
| `host`, `os` | `gethostname` + `uname` |
| `cpu` | x86: la cadena de marca de CPUID (0x80000002–4); si no, `/proc/cpuinfo` (Linux) o `machdep.cpu.brand_string` (macOS) |
| `cores`, `logical_cpus` | núcleos físicos (pares (paquete, núcleo) distintos en sysfs; `RelationProcessorCore` en Windows; `hw.physicalcpu` en macOS) y CPUs lógicas en línea, de toda la máquina (no de la afinidad del proceso) |
| `compiler`, `flags` | compilador y flags **exactos** del build (inyectados por CMake) |
| `src_sha256` | SHA-256 del `single_include/PVSM.hpp` de PVSM, el archivo que se compila |
| `git` | commit de este repo (pvsm-bench); `-dirty` si `harness/` o `cmake/` difieren de él; `nogit` sin commit |
| `versions` | `pvsm=<versión>@<commit de PVSM>` (`-dirty` si su checkout difiere), Highway y cada baseline compilado |
| `hwy_static` | target de Highway de PVSM (estático, por `-march`) |
| `hwy_best` | mejor target que soporta la CPU (vqsort despacha hasta él) |
| `omp_proc_bind`, `omp_places` | variables de afinidad del proceso |
| `algo`, `in_place`, `parallel` | adaptador y sus propiedades |
| `type`, `dist`, `dist_param` | tipo de clave, distribución y parámetro usado (−1 = sin parámetro) |
| `n`, `threads`, `seed`, `warmup`, `flush_mb` | configuración de la celda |
| `rep` | índice de la repetición (0..R−1) |
| `time_ns`, `ns_per_elem` | tiempo de la llamada |
| `nivcsw` | cambios de contexto involuntarios durante la llamada |
| `verified` | 1 si la salida es correcta (orden + huella + guardas) |

## 6. Generadores (`generators.hpp`)

Cada elemento i es función pura de (distribución, parámetro, semilla, n, i) a través de
`hash64` de PBBS. Por eso la entrada no depende del número de hilos ni de la plataforma, y
no hace falta leer datos desde archivos generados aparte.

| Nombre | Definición | Origen citado |
|---|---|---|
| `uniform` | enteros: 64 bits aleatorios truncados a T; floats: uniforme en [−1, 1) | PBBS `randIntRange`; sort-research-rs `random` |
| `few_unique:k` | `ith(i) mod k`, k = 20 por defecto | sort-research-rs `random_d20` (`0..20`) |
| `sorted`, `reverse` | 0..n−1 y n−1..0 | sort-research-rs `ascending`, `descending` |
| `almost_sorted:s` | 0..n−1 y luego s intercambios `(ith(2i) mod n, ith(2i+1) mod n)`; s = ⌊√n⌋ | PBBS `almostSorted` / `almostSortedSeq` |
| `exponential` | `range = 2^(ith(2i) mod lg)`; `ith(range + ith(2i+1) mod range) mod n` | PBBS `expDist` / `exptSeq` |
| `zipf:e` | Zipf de exponente e = 1 sobre {1..n}, por rejection-inversion | sort-research-rs `random_z1` |
| `all_equal` | constante | PBBS `same` |

- **Equivalencia con PBBS, comprobada.** `tests/pbbs_equivalence.cpp` compila las funciones
  `almostSorted` y `expDist` de PBBS (verbatim, MIT) contra ParlayLib y compara: idénticas bit
  a bit para n = 10^3, 10^6+3 y 10^7 con `double`. Con `--type f64 --seed 0 --n 100000000`,
  `almost_sorted` y `exponential` son exactamente `almostSortedSeq_100M_double` y
  `exptSeq_100M_double` de PBBS comparisonSort. `uniform` no reproduce `randomSeq -t double`,
  que usa `std::uniform_real_distribution`, cuya implementación depende de la biblioteca estándar.
- **Zipf, comprobado.** Frecuencias empíricas con n = 10^6: k = 1 → 0.06957 (teórico 0.06948),
  k = 2 → 0.03469 (0.03474), k = 10 → 0.00693 (0.00695). Usa `log`/`exp` de la libm: el
  resultado puede diferir en el último bit entre libms y, con probabilidad despreciable, cambiar
  un rango.
- **Advertencias.** En `exponential` el sesgo está en la **multiplicidad** de las claves (son
  hashes), no en su magnitud. f32 representa exactamente sólo rangos < 2^24. El `1 << …` de
  PBBS es de 32 bits (UB para n ≥ 2^31); aquí es de 64 bits, así que por encima de 2^31 ya no
  hay equivalencia con PBBS.

## 7. Verificación

En **cada** repetición, fuera del timer, y a todos los algoritmos:
1. orden no decreciente con el `operator<` del tipo (con signo; sin NaN en las entradas);
2. mismo multiconjunto: cuenta, suma y XOR de `hash64(bits)` iguales a los de la entrada;
3. guardas de 64 elementos tras `in` y `out` intactas (detecta escrituras fuera de rango).

Una repetición incorrecta se escribe con `verified = 0` y el proceso termina con código 1.
`−0.0` y `+0.0` tienen bits distintos: la huella exige que cada uno siga presente, no su orden
relativo. PVSM no es estable y no se exige estabilidad.

## 8. Añadir un baseline sin tocar `main.cpp`

1. En `baselines.hpp`: incluir su header y añadir una línea a `registry<T>()` dentro de
   `#if PVSM_BENCH_HAVE_<X>`. Si necesita flags propios que chocan con otros (caso
   x86-simd-sort con y sin OpenMP), ponerlo en `adapters/<x>.cpp`.
2. En `CMakeLists.txt`: `option(PVSM_BENCH_<X> …)`, obtenerlo con `fetch_pinned(nombre URL
   SHA256)` o `find_package`, definir `PVSM_BENCH_HAVE_<X>=1` y añadir su versión a `VERSIONS`.
3. Declarar en el adaptador si es in-place y si es paralelo; si ignora `set_threads`, pasarle
   `g_threads` explícitamente (como `ips4o` y `boost_bis`).
4. Correr `protocol/smoke.txt`: todas las filas deben salir `verified = 1`.

Variantes de PVSM (B fijo, sin caché, etc.) se añaden igual, como adaptadores con otro nombre
(`pvsm_inplace` es el ejemplo). Así se evita el problema del bench anterior, donde cada
variación era un argumento más del `main`.

## 9. Plataformas

```
# Linux x86-64 y ARM (NEON/SVE): gcc o clang; -march=native elige AVX2/AVX-512/NEON/SVE
cmake -S harness -B build/harness -G Ninja -DCMAKE_BUILD_TYPE=Release [-DCMAKE_PREFIX_PATH="<hwy>"] \
      [-DFETCHCONTENT_SOURCE_DIR_PVSM=<checkout de PVSM>]      # sin esto: tag v0.1.0 de GitHub
cmake --build build/harness && (cd build/harness && ctest) && ./build/harness/pvsm_bench --list
python3 harness/scripts/run_matrix.py --matrix harness/protocol/smoke.txt --out results/<fecha>_<host>_smoke/smoke.csv

# Windows, MinGW-w64 (MSYS2 UCRT64): el mismo comando cmake
# Windows, clang-cl:  -DCMAKE_CXX_COMPILER=clang-cl -DPVSM_BENCH_ARCH=znver3   (→ /clang:-march=…)
# Windows, cl.exe:    -DPVSM_BENCH_ARCH=AVX2 (o AVX512)                        (→ /arch:… /openmp:llvm)
```

x86-simd-sort se desactiva solo fuera de x86. IPS4o necesita TBB para su código paralelo, como
en su propio CMakeLists; sin TBB se desactiva con un aviso. `std_par` con libstdc++ necesita
TBB: sin TBB se desactiva, porque correría secuencial en silencio. En MSVC usa el backend propio
de la STL, que **no respeta** un límite de hilos. Origami está apagado por defecto (GPLv3, no se
distribuye); con `-DPVSM_BENCH_ORIGAMI=ON` busca los headers en `third_party/origami/`.

Estado comprobado el 2026-09-23 (PVSM 0.1.0, sin cpuinfo):

| Plataforma | Resultado |
|---|---|
| Linux x86-64, GCC 16.2, Ryzen 5 5600X (AVX2), PVSM 0.1.0 @ `230745c10430` | compila con los 11 adaptadores; smoke 143/143 celdas (11 adaptadores × 8 distribuciones en u64 + 6 tipos en uniform) y 429/429 repeticiones `verified`; `pbbs_equivalence` OK (ctest) |

Estado comprobado el 2026-09-22 (amalgama anterior de PVSM en el repo del paper, con cpuinfo);
no re-verificado con 0.1.0 salvo la primera fila de arriba:

| Plataforma | Resultado |
|---|---|
| Linux x86-64, GCC 16.2, Ryzen 5 5600X (AVX2) | compila con los 11 adaptadores; smoke 35/35 celdas `verified`; `pbbs_equivalence` OK |
| Linux x86-64, Clang 22.1 (libstdc++) | compila y corre (`pvsm` f64 zipf verificado); `pbbs_equivalence` OK |
| Linux aarch64, GCC 16.1 cruzado (`armv8.2-a` y `+sve`) | `main.cpp` compila (sin enlazar: faltan Highway y cpuinfo para aarch64); los objetos usan `N_NEON` y `N_SVE` respectivamente |
| Windows, clang-cl 22 cruzado (xwin) | los adaptadores y `pbbs_equivalence.exe` compilan; **`main.cpp` no compila por `src/PVSM.hpp`**: `std::span<MergerNode>` es miembro de `MergerNode` (línea 968) y la STL de MSVC instancia su iterador con el tipo incompleto. Hay que corregirlo en `pvsm-include` (p. ej. puntero + tamaño) y regenerar la amalgama |
| Windows, MinGW / cl.exe | no probado aquí |

## 10. Pre-registro

Antes de la primera corrida confirmatoria (ver `protocol/PREREGISTRATION.md`):
1. congelar `protocol/matrix.txt` (celdas, `reps`, `processes`, `launcher`, `env`) y anotar su
   SHA-256;
2. anotar el tag y commit de PVSM y el SHA-256 de su `single_include/PVSM.hpp` (cmake los
   imprime; también van en cada fila del CSV), los commits de los baselines (los fija
   `CMakeLists.txt`) y el compilador;
3. escribir las hipótesis, el umbral δ por máquina, el estimador y la regla de decisión
   (IC 95 % del cociente por bootstrap jerárquico), y qué celdas son exploratorias;
4. publicar el archivo con fecha (commit firmado, OSF o Zenodo) **antes** de medir.

El manifiesto de cada corrida guarda el SHA-256 de la matriz y del binario, así que se puede
comprobar después que se corrió lo pre-registrado.

## 11. Qué cambió respecto del bench anterior (`../legacy/pvsm_bench.cpp`)

| Punto de la checklist | Antes | Ahora |
|---|---|---|
| Estimador | best-of-reps (mínimo) | cada repetición al CSV; mediana/IQR/mín sólo en stderr |
| IC | ninguno | datos por proceso × repetición para bootstrap jerárquico (análisis pendiente) |
| Warm-up | ninguno: la repetición 0 cuenta | `--warmup`, verificado |
| Verificación | `is_sorted` sólo en la repetición 0 | orden + multiconjunto + guardas, en cada repetición y para todos |
| Semilla | `mt19937_64(0xC0FFEE)` fija en el código, no registrada | `--seed`, en el CSV; generador de contador portable |
| Distribuciones | 2 (`full`, `lowcard`) | 8, cada una con su origen citado; equivalencia con PBBS comprobada |
| Datos | en el flujo Windows (`winbuild/gendata.c`, `mkdata.py`) se leían de archivos generados aparte | siempre generados en el proceso a partir de (dist, semilla, n) |
| Metadatos | `printf` sin máquina ni flags | 17 columnas de máquina, build y versión en cada fila |
| Un proceso por implementación | std y PVSM en el mismo proceso (bucles separados) | un proceso por celda; orden aleatorio por bloques |
| Asimetría de memoria | `out` reservado **dentro** del timer sólo para PVSM | buffers pre-reservados para todos; `pvsm_inplace` mide aparte la reserva + copia |
| Hot/cold | no | `--flush-mb` |
| Afinidad | no registrada | `launcher` y `env` pre-registrados; `OMP_PROC_BIND`/`OMP_PLACES` en el CSV |
| Hilos de baselines | sólo OpenMP | OpenMP, TBB `global_control`, `PARLAY_NUM_THREADS`, argumento explícito |
| Variantes | `B` como argumento del CLI y `switch` en `main` | variantes = adaptadores; `main` no cambia |

## 12. Pendiente / decisiones abiertas

- `analysis/stats.py`: mediana + IC 95 % del cociente por bootstrap jerárquico (proceso ×
  repetición) y δ. El CSV ya tiene los niveles; el script no está escrito.
- Contadores de hardware y energía (RAPL): corrida separada. No se mezclan con la medición de tiempo.
- Datasets reales (SOSD `wiki_ts`; ver `.knowledge/references/datasets.md`): añadir una
  "distribución" `file:<ruta>` que lea claves binarias y verifique su SHA-256. La lectura es
  de un dataset externo y publicado, no de un CSV generado por nosotros.
- Las decisiones del autor están en §"Decisiones abiertas" de `.knowledge/guidelines/harness-existentes.md`.
