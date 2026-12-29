Windows 桌面小狗 V1.0
====================

一、运行要求
- Windows 10 或 Windows 11
- Python 3.10 或更新版本（首次运行需要联网安装 PySide6）

二、启动
1. 解压整个 DesktopPuppy 文件夹，不要单独移动 desktop_puppy.py。
2. 双击“启动小狗.bat”。
3. 首次启动会安装依赖，稍等片刻。

三、操作
- 左键点击：抚摸/互动
- 按住左键拖动：移动小狗
- 右键：打开菜单
- 双击：睡觉/起床
- 右键菜单可喂食、开启/关闭开机启动、切换始终置顶、退出。

四、打包成 EXE（可选）
在此文件夹打开 CMD，运行：
  py -3 -m pip install pyinstaller
  py -3 -m PyInstaller --noconsole --onefile --add-data "assets;assets" desktop_puppy.py
打包结果在 dist\desktop_puppy.exe。

注意：本版本的“桌面模式”采用透明无边框浮动窗口；开启置顶时会显示在其他窗口上方。它不是嵌入 Windows 桌面图标层的壁纸组件。动画素材为九宫格静态姿势切换，后续可升级为更流畅的逐帧动画。
