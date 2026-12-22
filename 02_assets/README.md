# 资产清单

几何、相机、天空、材质和粒子显示原型直接存储在 01_project 的 Blender 数据块中。无需下载模型、环境图、贴图或字体。03_cache 下的体积序列只记录实际二级粒子的光学密度，已从两个工程分别相对引用。

source 下提供本项目的程序化建模与核验源代码。Blender 端需要 4.2.23 LTS 内置的 bpy、NumPy、pyopenvdb 与 zstandard。独立工具采用 Python 3.12，制作和复核图像用 NumPy、Pillow 及带 libx264、libvmaf 的 FFmpeg。restore.py 只需 Python 3.10 或更新版本的标准库。打开场景无需运行代码，无需安装插件。
