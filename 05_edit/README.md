# 原生 VSE 套底

打开 BB2713_Edit.blend。唯一图像序列条带的起始帧为 1，时长 384 帧，通道 1，引用 `//../04_render/shot_01/`。24 fps、1920×1080、无变速、无音轨、无叠字。Cycles 端已完成 AgX 显示变换，序列为显示编码 RGB 数值。套底采用 Non-Color 输入和序列空间、浮点条带、Raw 显示与零抖动，保留这些码值。再次套用 AgX 会改变对比度。

重建请先复制工程树到单独目录。以下命令在副本根目录执行，会更新副本中的剪辑文件。根据本机安装位置将命令中的程序名替换为带引号的可执行文件路径。

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 11 -P "02_assets/source/edit.py" -- build "." "../edit-samples" 1 151 236 384
python "02_assets/source/check_edit.py" ffmpeg "04_render/shot_01" "../edit-samples" 1 151 236 384
```

对照使用无损 RGB48 解码，逐像素逐通道计算原序列与套底复渲的最大绝对误差，单位为 16 位整数的最低有效位。
