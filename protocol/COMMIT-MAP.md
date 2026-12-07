# Map from the original PVSM commit hashes to the published ones

The history of the PVSM repository was rewritten once, on 6 December 2026, before it was archived with the data. Only the author and committer e-mail of each commit changed, to GitHub's no-reply address. Every file, every message and every tree is identical, so each commit got a new hash. The table lists the commits of the published branches `main` and `release/0.1.0`.

The result tables record the code they ran in two ways:

- `src_sha256`: the SHA-256 of `single_include/PVSM.hpp`. It does not depend on the commit, and it is the same before and after the rewrite (`145c94650a…` for the main campaigns).
- the `versions` column, `pvsm=0.1.0@6806a788c532`, which names a commit by its original hash. In the published history that commit is `c2cbb73…` (tag `v0.1.0`).

Check: `git show v0.1.0:single_include/PVSM.hpp | sha256sum` must start with `145c94650a`.

| Original | Published |
|---|---|
| `01f8fbe5fdb0` | `982c6990a979` |
| `02aba1c5ee5a` | `ec83036c4b98` |
| `02ac4fd94542` | `9e7ff97022b6` |
| `0503706081eb` | `11a5fc0ffad2` |
| `08d6c67a9b59` | `633627f74c26` |
| `09ec796ec379` | `0674e8f0836b` |
| `129d53f67a27` | `f0f12e957c36` |
| `175155e2a15d` | `a15dc8f93266` |
| `18ee7a9ce154` | `d1889c47a792` |
| `2305e7d5d187` | `5b36636d1c0a` |
| `230745c10430` | `43729c0a308e` |
| `2eb02fa9cf21` | `de885b5d6b8c` |
| `2ed0352dd4f4` | `4d7c99f7a596` |
| `2ee53a77b4a2` | `31b43ac8ea8a` |
| `3023aa3d05d0` | `27cd223dea00` |
| `3e218ff50c88` | `0e0b813a46be` |
| `400973f66555` | `5090ce3b4833` |
| `400f57279f7b` | `bf1663e2c88f` |
| `439d48388227` | `08db90e94e9e` |
| `4a80a4c011ed` | `3e6b129792f5` |
| `4bcd3b8d8948` | `34ad4f25ccf1` |
| `4d8cf910473b` | `246f6ef4e083` |
| `51245dc74804` | `1120b8a82197` |
| `54ebd252b519` | `34d68c67dd14` |
| `580630c4941d` | `1788d03424ed` |
| `5c3ae0a3fb85` | `61e0eb47b54e` |
| `606dc590ce29` | `7cdca37ce56e` |
| `6421658315de` | `37ad84ed86a3` |
| `6806a788c532` | `c2cbb739624d` |
| `71b46c2b323d` | `8a164c7c06ec` |
| `73d1ef1ed0c3` | `e5ab1db6b1cc` |
| `74cabd5a1ea0` | `f563949b41f5` |
| `77eff3d2eac8` | `2c4543870b87` |
| `83af7f8aa2a8` | `19cd453c86e8` |
| `84f39f897f32` | `c4f371796c99` |
| `8601cc5c2b4b` | `192c4865b16c` |
| `866d4afc6b85` | `f25881fea83c` |
| `8762cf2d23db` | `658b26791b6a` |
| `87c848d6c342` | `44ffdaebf13f` |
| `952ec5723160` | `36af3868dcfd` |
| `954f33b8d3ff` | `59842e49622a` |
| `9630f14214c0` | `9798f688bd9c` |
| `9e2666d66274` | `0a260b3ee2cc` |
| `a0ed538da926` | `125523ceaa19` |
| `ab620950fca3` | `4fc0e67a78f7` |
| `afb0a31e92b6` | `29c4e9b826ac` |
| `b110d8db0b87` | `2e2c030f4070` |
| `b1164df36650` | `cf1b6bb3d378` |
| `b1d522be4600` | `e1ae4a8d824b` |
| `b211f8a1cc3f` | `0d57aab92630` |
| `b35bb7fdd957` | `9d9730afaf2c` |
| `bd7c0ffff24f` | `dcb352e046fe` |
| `bdecf61f2369` | `fd8f4e35be18` |
| `cbcbd5f4e658` | `909eed7d1e14` |
| `d7ebfeb7a814` | `d33e96109e8e` |
| `da19bb4cbe1d` | `0d13965042aa` |
| `db159e9ea365` | `4c1e0db8590b` |
| `de72b4a53f4a` | `b89547542c46` |
| `e2712c242697` | `33239a351bc7` |
| `e99e5dedffdc` | `6a5b18006c91` |
| `ea21d4627c13` | `6083228fdba8` |
| `eb42ce93624b` | `05bb183ae63e` |
| `f4dd3c643120` | `05f3c2c7e6fd` |
| `f692727d8ad6` | `531affd77bf1` |
| `f7cf09311aa8` | `58fd390694e0` |
| `f8f3604c85dc` | `9beae950f309` |
| `fbf714f1c304` | `54587ac26771` |
| `fe6592842775` | `75fba080a6bc` |
