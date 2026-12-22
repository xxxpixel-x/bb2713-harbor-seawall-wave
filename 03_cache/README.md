# 双组求解和复建

每组均有 config、data、mesh、particles 四个逐帧子目录。连续 0001–0384，单位为米。液体数据与二级粒子为 OpenVDB，表面为 BOBJ.GZ，配置为 UNI。直接打开工程时保留整个还原树。FLIP 对象的缓存指向对应 A 或 B 目录。另有 mist_A 和 mist_B 两组用于颗粒光学密度的 OpenVDB，取自各自的原生二级粒子位置。

- 液域从 (−21, −16, −3.1) 到 (11, 16, 16.1)，最长边 32 m，160 格，格长 0.20 m，网格放大率 2，重建半径 1.48。FLIP，时间倍率 0.32，开启自适应，CFL 1.6，最大 6 子步。第 1 帧是初始条件，不另设隐藏预热。
- 初始海面速度 (0.65, 0.34, 0)，非均匀浪体速度 (1.68, 12.75, 0.42)，均为一次性 Geometry。黑色橡胶柱、系缆桩、爬梯、灯标与细栏杆为可见细部，碰撞简化为码头主体与防浪墙。B 移除两件碰撞与主岸壁全部可见设施。远景构筑物在求解区外，两边一致。
- 二级粒子 SPRAY、FOAM 开启，BUBBLE 关闭。只在当前值不符合时写开关，防止重复赋值产生翻转。浪峰/卷气采样 36 / 8，寿命 12–32。着色用密度以 0.1 m 体素三线性累加，再以相邻三点核平滑。每帧独立构建，未插帧、未另行生成轨迹。远海为静态程序材质背景。边缘透明过渡仅用于把域外远海接到画面边缘。
- 重建可以使用下列命令从空白目录独立开始，各跑一次。先保留原工程，切勿覆盖原缓存。将 GROUP 换为 A 或 B，将 DIR 换为新的同一工作树。只用 Blender 4.2.23 LTS。重烘因系统并行调度、浮点与文件标识可能出现差异。原交付哈希只对随包字节有效。

```text
blender -b -t 12 --factory-startup --disable-autoexec --python-exit-code 11 -P "02_assets/source/bake.py" -- "DIR" 160 GROUP
blender -b -t 12 --factory-startup --disable-autoexec "DIR/01_project/BB2713_harbor_seawall_GROUP.blend" --python-exit-code 11 -P "02_assets/source/aerosol.py" -- "DIR/03_cache/mist_GROUP" all
blender -b -t 12 --factory-startup --disable-autoexec "DIR/01_project/BB2713_harbor_seawall_GROUP.blend" --python-exit-code 11 -P "02_assets/source/measure.py" -- "DIR/measure"
blender -b -t 12 --factory-startup --disable-autoexec "DIR/01_project/BB2713_harbor_seawall_GROUP.blend" --python-exit-code 11 -P "02_assets/source/render.py" -- dress "DIR"
```

两侧完成后用 `python "02_assets/source/compare.py" "DIR/measure" "DIR/08_preview"` 汇总。measure.py 直接读取 velocity 网格，不使用表面网格上的 velocity 属性。装饰脚本只对尚未装饰的求解工程执行一次。

### 初始化说明

Blender 在读取序列元数据时可能先访问索引 0。每组光学密度附带 mist_0000.vdb，内容与无粒子的 mist_0001.vdb 相同，仅供初始化。液体模拟、相机时间轴、剪辑、对照及成片仍全部为 1 至 384 帧。没有复制任何运动帧。
