# BB2713 · 制作与核验记录

本记录使用本地实际运行的命令与终端原行摘录，时间为北京时间。命令保留工具变量，省略本机路径绑定、环境变量设置、日志重定向与等待循环。脚本在制作工作区的 scripts 下运行，交付副本在 02_assets/source。$bl 为 Blender，$py 为独立 Python，$ff 与 $probe 为 FFmpeg 和 ffprobe 可执行文件。独立 Python 显式指向 3.12.14。所有 Blender 工程打开测试均为出厂设置并禁用自动运行。请在独立目录复建，避免覆盖现有工程。

## 运行环境

```powershell
& $py -c "import sys,platform,numpy,PIL;print(platform.platform(), 'CPython',sys.version.split()[0],'NumPy',numpy.__version__,'Pillow',PIL.__version__)"
& $bl --version | Select-Object -First 4
& $ff -version | Select-Object -First 1
& $probe -version | Select-Object -First 1
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
```

```text
Windows-11-10.0.26300-SP0 CPython 3.12.14 NumPy 2.3.5 Pillow 13.0.0
Blender 4.2.23 LTS
	build date: 2026-07-21
	build time: 01:34:46
	build commit date: 2026-07-20
ffmpeg version 9.0.2-full_build-www.gyan.dev Copyright (c) 2000-2026 the FFmpeg developers
ffprobe version 9.0.2-full_build-www.gyan.dev Copyright (c) 2007-2026 the FFmpeg developers
name, driver_version, memory.total [MiB]
NVIDIA GeForce RTX 5080 Laptop GPU, 616.56, 16303 MiB
```

```text
BLENDER 4.2.23 LTS 3.11.7 (main, Feb  5 2024, 18:45:06) [MSC v.1928 64 bit (AMD64)] pyopenvdb 0.16.0
```

CPU 为 Core Ultra 9 275HX，内存 31.43 GiB。Blender 内置 Python 3.11.7，仿真与读场使用随附的 pyopenvdb。压缩工程检查使用内置 zstandard 0.16.0。

## 独立烘焙与读取

### A · 有码头与压顶碰撞

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/bake.py' -- 'delivery/BB2713_HarborSeawall_WaveHit' 160 A
```

```text
SECONDARY A (True, True, False) ['Liquid', 'Spray', 'Foam']
Blender 4.2.23 LTS (hash d0cbe84903e8 built 2026-07-21 01:34:46)
SECONDARY A (True, True, False) ['Liquid', 'Spray', 'Foam']
BEGIN BAKE A 160 384 //../03_cache/A OPENVDB BOBJECT Mon Dec 21 20:53:05 2026
Info: Fluid: Bake All complete! (904.26)
END BAKE A 160 {'FINISHED'} 904.993 Mon Dec 21 21:08:10 2026 True 384
SECONDARY A (True, True, False) ['Liquid', 'Spray', 'Foam']
BYTES A 11065876531
```

SPLAT 各数依次为帧号、喷溅数、泡沫数、密度活跃体素数、文件字节和该次调用累计秒数。已生成的试帧密度在同一缓存上保留，all 跳过已存在项。

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/aerosol.py' -- 'delivery/BB2713_HarborSeawall_WaveHit/03_cache/mist_A' 151 170
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/aerosol.py' -- 'delivery/BB2713_HarborSeawall_WaveHit/03_cache/mist_A' 207 236
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/aerosol.py' -- 'delivery/BB2713_HarborSeawall_WaveHit/03_cache/mist_A' 1 38 56
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/aerosol.py' -- 'delivery/BB2713_HarborSeawall_WaveHit/03_cache/mist_A' 58 119
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/aerosol.py' -- 'delivery/BB2713_HarborSeawall_WaveHit/03_cache/mist_A' 321
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/aerosol.py' -- 'delivery/BB2713_HarborSeawall_WaveHit/03_cache/mist_A' all
```

```text
SPLAT 1 0 0 0 659 0.42
```

```text
SPLAT 96 9060 71440 198629 676260 39.05
SPLAT 206 38979 173680 553394 1759751 100.18
SPLAT 384 28076 350611 392160 1238741 224.5
```

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/measure.py' -- 'work/field'
```

```text
READ DONE A 212.88 {'return': 388, 'corner': 218}
```

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/render.py' -- dress work
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/blend_paths.py' -- clean 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/inspect_project.py' -- 
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']
DRESS A True True False 52
SAVED A
ZSTD BB2713_harbor_seawall_A.blend raw 10775272 cleared 1 paths=0 local_users=0
```

```text
OPEN BB2713_harbor_seawall_A.blend objects 52 orphans [] missing [] linked 0
FLIP A 160 FLIP 0.3199999928474426 SPRAY FOAM BUBBLE (True, True, False) baked True 384
PAIR-SIGNATURE ce801d9b57e3ea898d628854571a8575f48faa5d55c50311e7f93bff848e62d7 EFFECTORS ['Obstacle | quay and heel', 'Obstacle | wave return']
OPTICS 35.0 0.0338541679084301 samples 36 transparent 64
LOOK-SIGNATURE 16fc65b97b49198f969d4bb258ddbca3dace835a91dd5edca7ee94af6688cb8f GRAINS [('Liquid', 0.05), ('Spray', 0.012), ('Foam', 0.021)]
MIST //..\03_cache\mist_A\mist_0001.vdb 384
CACHE A 1 238310 [491423, 0, 0] VOLUME 1
CACHE A 96 269408 [604543, 9060, 71440] VOLUME 96
SIZES A 151 Spray 20979 0.0057617840357124805 0.008895023725926876 0.011997995898127556
SIZES A 151 Foam 132524 0.010083122178912163 0.015505004674196243 0.020996492356061935
CACHE A 151 286036 [645401, 20979, 132524] VOLUME 151
CACHE A 220 290158 [607931, 35485, 181262] VOLUME 220
CACHE A 320 282562 [612787, 25775, 274779] VOLUME 320
CACHE A 384 289970 [646249, 28076, 350611] VOLUME 384
CACHE FILES OK A 1920
VERIFIED BB2713_harbor_seawall_A.blend
```

### B · 移除两件碰撞和可见码头

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/bake.py' -- 'delivery/BB2713_HarborSeawall_WaveHit' 160 B
```

```text
SECONDARY B (True, True, False) ['Liquid', 'Spray', 'Foam']
Blender 4.2.23 LTS (hash d0cbe84903e8 built 2026-07-21 01:34:46)
SECONDARY B (True, True, False) ['Liquid', 'Spray', 'Foam']
BEGIN BAKE B 160 384 //../03_cache/B OPENVDB BOBJECT Mon Dec 21 21:03:19 2026
Info: Fluid: Bake All complete! (857.88)
END BAKE B 160 {'FINISHED'} 858.711 Mon Dec 21 21:17:37 2026 True 384
SECONDARY B (True, True, False) ['Liquid', 'Spray', 'Foam']
BYTES B 12209235622
```

SPLAT 各数依次为帧号、喷溅数、泡沫数、密度活跃体素数、文件字节和该次调用累计秒数。已生成的试帧密度在同一缓存上保留，all 跳过已存在项。

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend' --python-exit-code 11 -P 'scripts/aerosol.py' -- 'delivery/BB2713_HarborSeawall_WaveHit/03_cache/mist_B' all
```

```text
SPLAT 1 0 0 0 659 0.38
SPLAT 96 17786 89363 284248 923903 44.13
SPLAT 206 13875 249546 431029 1345383 116.75
SPLAT 384 27676 437975 426467 1299809 253.29
```

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend' --python-exit-code 11 -P 'scripts/measure.py' -- 'work/field'
```

```text
READ DONE B 198.53 {'return': 207, 'corner': 173}
```

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend' --python-exit-code 11 -P 'scripts/render.py' -- dress work
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/blend_paths.py' -- clean 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend' --python-exit-code 11 -P 'scripts/inspect_project.py' -- 
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']
DRESS B True True False 14
SAVED B
ZSTD BB2713_harbor_seawall_B.blend raw 9651056 cleared 1 paths=0 local_users=0
```

```text
OPEN BB2713_harbor_seawall_B.blend objects 14 orphans [] missing [] linked 0
FLIP B 160 FLIP 0.3199999928474426 SPRAY FOAM BUBBLE (True, True, False) baked True 384
PAIR-SIGNATURE ce801d9b57e3ea898d628854571a8575f48faa5d55c50311e7f93bff848e62d7 EFFECTORS []
OPTICS 35.0 0.0338541679084301 samples 36 transparent 64
LOOK-SIGNATURE 16fc65b97b49198f969d4bb258ddbca3dace835a91dd5edca7ee94af6688cb8f GRAINS [('Liquid', 0.05), ('Spray', 0.012), ('Foam', 0.021)]
MIST //..\03_cache\mist_B\mist_0001.vdb 384
CACHE B 1 253266 [502549, 0, 0] VOLUME 1
CACHE B 96 289496 [608630, 17786, 89363] VOLUME 96
SIZES B 151 Spray 17111 0.0057617840357124805 0.008824163116514683 0.011997995898127556
SIZES B 151 Foam 166832 0.010083122178912163 0.015505004674196243 0.020996492356061935
CACHE B 151 289228 [614401, 17111, 166832] VOLUME 151
CACHE B 220 293024 [636254, 14628, 266505] VOLUME 220
CACHE B 320 293574 [656536, 37242, 339504] VOLUME 320
CACHE B 384 282602 [657828, 27676, 437975] VOLUME 384
CACHE FILES OK B 1920
VERIFIED BB2713_harbor_seawall_B.blend
```

## A/B 定量判据

PAIR-SIGNATURE 比对两组初始液体网格与速度、域、非缓存标量求解参数、相机、光源和粒径。LOOK-SIGNATURE 比对世界、水、颗粒原型、光学密度与域外海面的节点连接、输入、部分节点参数、显示和采样设置。两类摘要在两组各自吻合。独立缓存本身不同。CACHE 行依次为组别、帧、液面顶点数、液体/喷溅/泡沫粒子数以及密度帧号。

逐帧读场与阈值见 08_preview/causal_ab_frames.csv、causal_ab_metrics.json、02_assets/source/measure.py 和 compare.py。判据对净空飞沫检查连续上升和回落，并对至少 48 帧的轨迹检查拟合误差和重力。过角轨迹要求从 F166 起选取，先越过端头 X 线再过 Y 线，沿途不得有点进入码头轮廓，水平净移至少 2 m，方向余弦均值超过 0.8。另检查 F240–384 全部有效步中右端向港池输运占比 A 超过 B 的 1.5 倍。计数、过滤条件与小件穿插范围见 DELIVERY.md。

```powershell
& $py 'scripts/compare.py' 'work/field' 'delivery/BB2713_HarborSeawall_WaveHit/08_preview'
```

```text
LATE CORNER A 2163279 10415710 0.20769385860397419 [(188, 384, 188, 289, 0, False), (205, 320, 221, 294, 0, True), (119, 193, 123, 178, 0, True), (194, 301, 216, 297, 0, True)]
A {'impact_p95_m': 5.65, 'impact_max_m': 7.41972, 'spray_top_m': 12.58047, 'clear_spray': 3124.0, 'high_spray': 5452.0, 'rising': 1400.0, 'falling': 2018.0, 'up_p95_mps': 3.89965, 'down_p95_mps': 3.43391, 'internal_vertices': 0.0, 'foam_all': 351470.0, 'spray_all': 38979.0} 0.2709207065786464 0.9992820661260559 {'return': 388, 'corner': 218}
LATE CORNER B 618913 12991939 0.04763823167581067 [(119, 273, 220, 128, 92, False), (131, 249, 140, 135, 5, False), (119, 255, 179, 136, 43, False), (121, 191, 172, 128, 44, False)]
B {'impact_p95_m': 2.85, 'impact_max_m': 3.67683, 'spray_top_m': 5.03936, 'clear_spray': 3.0, 'high_spray': 3.0, 'rising': 2.0, 'falling': 0.0, 'up_p95_mps': 0.67176, 'down_p95_mps': 0.0, 'internal_vertices': 0.0, 'foam_all': 437975.0, 'spray_all': 37735.0} 0.04208306045189167 0.999692233914232 {'return': 207, 'corner': 173}
GRAVITY {'time_scale': 0.32, 'target_shot_accel_mps2': -1.004544, 'best_arc_physical_accel_mps2': -9.809812368714553} CLEARANCE {'crown_core': 0, 'fender_overlap': 311, 'bollard_overlap': 32, 'deck_skin': 10634}
{'same_resolution_and_flags': True, 'runup': True, 'spray': True, 'foam': True, 'ballistic_arc': True, 'corner_crossing': True, 'late_corner_transport': True, 'quay_core': True}
```

```powershell
& $py 'scripts/clearance.py' 'delivery/BB2713_HarborSeawall_WaveHit'
```

```text
PROJECTION A frame 144 max_m 6.42997 frames_above 303
IMPACT {'group': 'A', 'frame': 157, 'impact_top_x': -3.95, 'impact_top_y': -2.45, 'impact_top_z': 7.41972, 'crown_projection_max_m': 6.20967, 'crown_vertices_above_3_9': 1966, 'behind_max_m': 5.12848, 'behind_vertices_above_3_9': 711, 'arc_z_m': 12.00513, 'local_surface_m': 3.06921, 'clearance_m': 8.93592}
ARC APEX {'group': 'A', 'frame': 180, 'impact_top_x': -3.25, 'impact_top_y': -2.45, 'impact_top_z': 6.78429, 'crown_projection_max_m': 5.15, 'crown_vertices_above_3_9': 1320, 'behind_max_m': 4.16944, 'behind_vertices_above_3_9': 459, 'arc_z_m': 12.4791, 'local_surface_m': 2.45, 'clearance_m': 10.0291}
PROJECTION B frame 96 max_m 3.67953 frames_above 0
IMPACT {'group': 'B', 'frame': 157, 'impact_top_x': -2.15, 'impact_top_y': 0.75, 'impact_top_z': 1.35959, 'crown_projection_max_m': 1.45, 'crown_vertices_above_3_9': 0, 'behind_max_m': 2.35329, 'behind_vertices_above_3_9': 0, 'arc_z_m': None, 'local_surface_m': None, 'clearance_m': None}
RAW SURFACES 768 CLEAR SAMPLES 169 seconds 5.94
```

独立复核将 BOBJ.GZ 顶点按固定域变换还原至世界坐标，对照原有逐帧顶点数、P95 与最高点，再测压顶投影、其后方与飞沫净空。

## 定妆重帧

正式 A 缓存上的 1920×1080 试渲，含密集喷溅。后续统一调整两组海面外围着色并重新从 F1 渲染。此节为工期测试，完整影片的耗时另列。

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']
SETTINGS A 40 0.03400000184774399 100 16
FRAME A 151 19.203 10171371 19.203 Mon Dec 21 20:59:50 2026
FRAME A 170 20.534 10295411 39.738 Mon Dec 21 21:00:11 2026
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']
SETTINGS A 40 0.03400000184774399 100 16
FRAME A 207 23.472 10324444 23.473 Mon Dec 21 21:02:29 2026
FRAME A 236 21.095 10201695 44.569 Mon Dec 21 21:02:50 2026
```

### 最终定妆与外围反弹实测

先在 01_project 放入各组未装饰的求解副本。以下 test 调用不保存工程。定妆后原始粒径取样见重开记录 SIZES，依次为组、帧、类别、样本数、最小、中位、最大。两组在 11.50–14.05 m 对粒子与密度共同渐隐。B 两帧按相同帧序、独占渲染设备测试透明反弹。第二帧包含逆序读缓存耗时。此处采用 64。

```powershell
$env:TEST_TRANS='64'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/render.py' -- test work/storm/v3/A64 157 1 321
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']\nSETTINGS A transparent 64 samples 36 0.035999998450279236 100 16\nFRAME A 157 19.045 9956732 19.046 Mon Dec 21 22:57:16 2026\nFRAME A 1 7.032 9434600 26.079 Mon Dec 21 22:57:24 2026\nFRAME A 321 16.062 9702070 42.142 Mon Dec 21 22:57:40 2026
```

```powershell
$env:TEST_TRANS='64'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend' --python-exit-code 11 -P 'scripts/render.py' -- test work/storm/v3/B64 384 317 1
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']\nSETTINGS B transparent 64 samples 36 0.035999998450279236 100 16\nFRAME B 384 17.668 9620993 17.669 Mon Dec 21 22:58:00 2026\nFRAME B 317 24.639 9649523 42.308 Mon Dec 21 22:58:25 2026\nFRAME B 1 12.798 9442254 55.106 Mon Dec 21 22:58:38 2026
```

```powershell
$env:TEST_TRANS='32'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend' --python-exit-code 11 -P 'scripts/render.py' -- test work/storm/v3/B32 384 317
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']\nSETTINGS B transparent 32 samples 36 0.035999998450279236 100 16\nFRAME B 384 17.827 9621286 17.827 Mon Dec 21 22:58:58 2026\nFRAME B 317 25.089 9649750 42.917 Mon Dec 21 22:59:23 2026
```

```powershell
$env:TEST_TRANS='256'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_B.blend' --python-exit-code 11 -P 'scripts/render.py' -- test work/storm/v3/B256 384 317
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']\nSETTINGS B transparent 256 samples 36 0.035999998450279236 100 16\nFRAME B 384 17.715 9620955 17.715 Mon Dec 21 22:59:44 2026\nFRAME B 317 24.851 9649787 42.566 Mon Dec 21 23:00:09 2026
```

```powershell
$env:TEST_TRANS='64'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/render.py' -- test work/storm/v3/A64 38 90 183 236 275 384
```

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']\nSETTINGS A transparent 64 samples 36 0.035999998450279236 100 16\nFRAME A 38 9.953 9520275 9.953 Mon Dec 21 23:00:22 2026\nFRAME A 90 11.935 9642102 21.888 Mon Dec 21 23:00:34 2026\nFRAME A 183 20.812 10052908 42.7 Mon Dec 21 23:00:55 2026\nFRAME A 236 20.412 9922118 63.112 Mon Dec 21 23:01:15 2026\nFRAME A 275 16.847 9764098 79.959 Mon Dec 21 23:01:32 2026\nFRAME A 384 15.106 9683073 95.065 Mon Dec 21 23:01:47 2026
```

```powershell
& $py 'scripts/check_bounces.py' $ff
```

以下按 RGB48 解码并换算为 8 位码值，比较同帧 32 或 64 对 256，near_black_new 为基准三通道均值高于 30、试验均值低于 10 的像素数。两帧实测仅代表所选机位与样本。

```text
DIFF 384 32 256 mae 0.00017968706 peak_darkening 2.6096013 over_8 0 over_20 0 near_black_new 0 where (np.int64(622), np.int64(1061))
DIFF 384 64 256 mae 6.922619e-05 peak_darkening 0.0038909912 over_8 0 over_20 0 near_black_new 0 where (np.int64(148), np.int64(525))
DIFF 317 32 256 mae 0.00021815603 peak_darkening 0.5732829 over_8 0 over_20 0 near_black_new 0 where (np.int64(846), np.int64(1642))
DIFF 317 64 256 mae 6.852187e-05 peak_darkening 0.0038909912 over_8 0 over_20 0 near_black_new 0 where (np.int64(2), np.int64(1893))
```

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/01_project/BB2713_harbor_seawall_A.blend' --python-exit-code 11 -P 'scripts/project_track.py' -- 
```

```text
PROJECTION Camera | East pier 35.0 0.0338541679084301 samples 116 max_error_px 0.00013683352375233455 ranges [(1187.9051, 1462.3339), (979.8914, 1050.6324), (6.528029, 8.812555)]
```

F205–320 轨迹按相机矩阵和 Blender 相机视图函数分别投影，距离小于外围衰减起点。曲线按原始网格计算，末段压顶厚残水也计入测区。

## 正式全量 Cycles 渲染

```powershell
& $py 'scripts/sequence.py' $bl 'delivery/BB2713_HarborSeawall_WaveHit' A 'delivery/BB2713_HarborSeawall_WaveHit/04_render/shot_01' 'work/logs'
```

```text
SOURCE A 5a39829167cc3f8594179bc6b5b8f6f84308898420622e375f19d00fd0ee792a
START A 0 render_A_1797865374.txt remaining 384 Mon Dec 21 23:02:54 2026
CHECK A 0 0 []
COMPLETE A frames 384 timings 384 seconds 8801.408 bytes 3745195734 Tue Dec 22 01:29:35 2026
```

A 组每帧平均 22.904 s，最慢 F158 为 39.988 s，PNG 合计 3,745,195,734 字节。两组并行时会共享 GPU。逐帧记录见 08_preview/frames_A.csv。

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']
SETTINGS A transparent 64 samples 36 0.035999998450279236 100 16
FRAME A 1 7.04 9434058 7.04 Mon Dec 21 23:03:02 2026
FRAME A 77 24.339 9615585 1031.516 Mon Dec 21 23:20:06 2026
FRAME A 151 37.406 9921507 3211.178 Mon Dec 21 23:56:26 2026
FRAME A 157 39.334 9956540 3437.936 Tue Dec 22 00:00:13 2026
FRAME A 207 27.881 10049079 4898.935 Tue Dec 22 00:24:34 2026
FRAME A 236 26.099 9922443 5688.511 Tue Dec 22 00:37:43 2026
FRAME A 321 20.208 9701518 7574.657 Tue Dec 22 01:09:09 2026
FRAME A 384 18.896 9683207 8795.381 Tue Dec 22 01:29:30 2026
```

```powershell
& $py 'scripts/sequence.py' $bl 'delivery/BB2713_HarborSeawall_WaveHit' B 'work/control' 'work/logs'
```

```text
SOURCE B 41ced10e38d1d156b346e1d9357bf1bed6c9f5b04e2665a397acd9823c07bc1c
START B 0 render_B_1797865374.txt remaining 384 Mon Dec 21 23:02:54 2026
CHECK B 0 0 []
COMPLETE B frames 384 timings 384 seconds 3798.589 bytes 241304001 Tue Dec 22 00:06:12 2026
```

B 组每帧平均 9.882 s，最慢 F316 为 15.776 s，PNG 合计 241,304,001 字节。两组并行时会共享 GPU。逐帧记录见 08_preview/frames_B.csv。

```text
OPTIX ONLY ['NVIDIA GeForce RTX 5080 Laptop GPU']
SETTINGS B transparent 64 samples 36 0.035999998450279236 50 8
FRAME B 1 3.204 560676 3.204 Mon Dec 21 23:02:58 2026
FRAME B 77 4.214 618960 314.305 Mon Dec 21 23:08:09 2026
FRAME B 151 13.306 642512 836.043 Mon Dec 21 23:16:51 2026
FRAME B 157 14.184 641410 907.666 Mon Dec 21 23:18:02 2026
FRAME B 207 8.444 639523 1498.006 Mon Dec 21 23:27:53 2026
FRAME B 236 10.268 641732 1850.116 Mon Dec 21 23:33:45 2026
FRAME B 321 14.828 640502 2946.516 Mon Dec 21 23:52:01 2026
FRAME B 384 9.758 626138 3794.853 Tue Dec 22 00:06:09 2026
```

## VSE 套底

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/edit.py' -- build 'delivery/BB2713_HarborSeawall_WaveHit' 'work/edit_samples' 1 151 236 384
& $py 'scripts/check_edit.py' $ff 'delivery/BB2713_HarborSeawall_WaveHit/04_render/shot_01' 'work/edit_samples' 1 151 236 384
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/blend_paths.py' -- clean 'delivery/BB2713_HarborSeawall_WaveHit/05_edit'
& $bl -b -t 12 --factory-startup --disable-autoexec 'delivery/BB2713_HarborSeawall_WaveHit/05_edit/BB2713_Edit.blend' --python-exit-code 11 -P 'scripts/inspect_project.py'
```

```text
VSE 384 //..\04_render\shot_01\ 384 Non-Color True Raw
RGB48 0001.png max [0, 0, 0] mean 0.0 samples 6220800
RGB48 0151.png max [0, 0, 0] mean 0.0 samples 6220800
RGB48 0236.png max [0, 0, 0] mean 0.0 samples 6220800
RGB48 0384.png max [0, 0, 0] mean 0.0 samples 6220800
```

```text
ZSTD BB2713_Edit.blend raw 504972 cleared 1 paths=0 local_users=0
```

```text
OPEN BB2713_Edit.blend objects 0 orphans [] missing [] linked 0
VSE SOURCES OK 384 //..\04_render\shot_01\
VERIFIED BB2713_Edit.blend
```

RGB48 为 FFmpeg 逐通道 16 位整数解码后的最大码值差、全通道均值和采样总数。每个通道的容差为 1 个最低有效位。

## 主片、预览与帧间核查

```powershell
& $py 'scripts/encode.py' $ff $probe 'delivery/BB2713_HarborSeawall_WaveHit' 'work/encode' 'work/control' main
```

```text
PROBE BB2713_final_16s_24fps.mp4 1920 1080 {'codec_name': 'h264', 'profile': 'High', 'level': 41, 'pix_fmt': 'yuv420p', 'color_space': 'bt709', 'color_transfer': 'bt709', 'color_primaries': 'bt709', 'color_range': 'tv', 'r_frame_rate': '24/1', 'avg_frame_rate': '24/1', 'nb_read_frames': '384', 'duration': '16.000000', 'width': 1920, 'height': 1080} ['ftyp', 'moov', 'free', 'mdat']
QUALITY {'frames': 384, 'vmaf_mean': 99.34555819791667, 'vmaf_min': 97.282215, 'mae_rgb8_worst': 1.0564872685185185, 'mae_worst_frame': 190, 'mae_rgb8_mean': 0.8753928750957808}
```

成片只含单路 H.264 视频。ffprobe 逐帧计数，另读取 MP4 顶层容器顺序。对比参考为原 PNG 序列按相同 BT.709 限幅转换的 YUV420P，libvmaf 对比成片解码结果。RGB8 MAE 独立比较逐帧 RGB 三通道 8 位码值。07_output 中保留探针、逐帧和汇总数据。

```powershell
& $py 'scripts/sheets.py' 'delivery/BB2713_HarborSeawall_WaveHit' 'work/control' 'work/encode'
& $py 'scripts/encode.py' $ff $probe 'delivery/BB2713_HarborSeawall_WaveHit' 'work/encode' 'work/control' preview
& $py 'scripts/frames.py' 'delivery/BB2713_HarborSeawall_WaveHit' 'work/control'
& $py 'scripts/evidence.py' 'delivery/BB2713_HarborSeawall_WaveHit' 'work/control' 'work/encode'
```

```text
PROBE shot_01_preview.mp4 960 540 {'codec_name': 'h264', 'profile': 'High', 'level': 41, 'pix_fmt': 'yuv420p', 'color_space': 'bt709', 'color_transfer': 'bt709', 'color_primaries': 'bt709', 'color_range': 'tv', 'r_frame_rate': '24/1', 'avg_frame_rate': '24/1', 'nb_read_frames': '384', 'duration': '16.000000', 'width': 960, 'height': 540} ['ftyp', 'moov', 'free', 'mdat']
PROBE BB2713_AB_Continuous.mp4 1920 600 {'codec_name': 'h264', 'profile': 'High', 'level': 41, 'pix_fmt': 'yuv420p', 'color_space': 'bt709', 'color_transfer': 'bt709', 'color_primaries': 'bt709', 'color_range': 'tv', 'r_frame_rate': '24/1', 'avg_frame_rate': '24/1', 'nb_read_frames': '384', 'duration': '16.000000', 'width': 1920, 'height': 600} ['ftyp', 'moov', 'free', 'mdat']
```

```powershell
& $py 'scripts/check_sync.py' $ff 'delivery/BB2713_HarborSeawall_WaveHit' 'work/control'
```

```text
PANEL A frames 384 mean_MAE 1.68814 worst_MAE 1.77777 better_than_neighbors 766 of 766
PANEL B frames 384 mean_MAE 2.06979 worst_MAE 2.11514 better_than_neighbors 766 of 766
```

对照视频逐帧去除顶部标签，两侧分别缩至 320×180，与源帧和相邻源帧比较 RGB8 平均绝对差。两侧各有 383 对相邻帧，向前和向后各比较一次。

```text
DECODED A 384 unique min_delta [0.319, 0.431, 0.22] max_delta [3.588, 6.438, 6.866] max_at [212, 221, 198] late_right 2.834
DECODED B 384 unique min_delta [0.367, 0.515, 0.379] max_delta [1.968, 3.287, 5.368] max_at [114, 42, 123] late_right 2.653
```

```text
EVIDENCE 768 samples
```

DECODED 检查 A/B 原帧解码后的 RGB8 哈希唯一性，按 480×270 计算相邻帧的全图、岸壁区与右下角平均绝对变化。连续编号、CRC、位深和 IEND 由序列渲染脚本验证。投影标记、箭头、标签均仅用于预览。

## 清单冻结前扫描

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/blend_paths.py' -- check 'delivery/BB2713_HarborSeawall_WaveHit'
& $py 'scripts/audit.py' 'delivery/BB2713_HarborSeawall_WaveHit' partial
```

```text
ZSTD BB2713_harbor_seawall_A.blend raw 10775272 cleared 0 paths=0 local_users=0
ZSTD BB2713_harbor_seawall_B.blend raw 9651056 cleared 0 paths=0 local_users=0
ZSTD BB2713_Edit.blend raw 504972 cleared 0 paths=0 local_users=0
```

```text
AUDIT partial files 4282 bytes 28010885320 absolute=0 users=0 credential_patterns=0 elapsed 138.187
```

```powershell
& $bl -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P 'scripts/cache_metadata.py' -- 'delivery/BB2713_HarborSeawall_WaveHit'
```

```text
VDB METADATA 2306 files 3074 grids names ['density', 'particles', 'particles_secondary', 'velocity'] keys ['class', 'file_base_resolution', 'file_bbox_max', 'file_bbox_min', 'file_compression', 'file_mem_bytes', 'file_voxel_count', 'file_voxel_size', 'is_saved_as_half_float', 'name'] paths=0 users=0 credential_patterns=0
```

工作区另对 03_cache 单独扫描并按偏移检查了 33 段疑似路径。它们位于 VDB 数值载荷，无文件路径字段。解压后的场景还出现与盘符开头相似的非 UTF-8 字节，核对为远海 118272 组三维顶点。扫描脚本只在该 float3 数组块的类型、长度、计数和 SHA-256 全部相符时跳过其中不能按 UTF-8 解码的匹配。保留所有顶点。场景中的真实本机目录已在重新开档前清理。

扫描在写入本记录和生成清单前运行。压缩工程按 Zstandard 流解压检查。PNG 校验每块 CRC、解码尺寸、无文本块和 EXIF。数值缓存内随机出现的路径状短字节段按偏移单独复核。完整清单另对新增文件计算 SHA-256，分卷、冷还原与清单自身的校验记录随外层发布资料提供，以免自引用。

### 还原工具修订

早期包通过只校验模式，在实际并行解压中途触发目标范围检查。复核当时已写出的 1801 项都在清单内。改为先逐级独占创建目录并核对真实路径，仅在目录检查通过后并行写入新文件。写入前复查祖先目录类型与链接状态。若失败请保留诊断输出，修复原因后改用新空目录。早期包已退出候选。修订后的脚本与本文一并纳入最终清单扫描，整包复验命令与结果由外层交付草稿单独记录。
