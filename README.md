# 奶龙 · Codex 桌宠

这是一个给 Codex 准备的 macOS 原生桌宠：平时安静趴在桌面边缘，不弹气泡、不抢戏；需要一点气氛时，点它一下，它就把 `捧腹大笑.gif` 里的经典笑场动作升级成高清小剧场。双击还能顺手打开 Codex，像是在说“别光看我乐，代码也该动一动了”。奶龙出击！哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈哈

## 使用

```bash
./Scripts/build-app.sh
open "dist/奶龙.app"
```

- 单击：从头完整播放一次高清捧腹大笑
- 动画中再点击：立即从头重播
- 动作由 9 个关键帧和 8 个手工补画的中间帧组成，共 17 帧单向播放
- 帧间隔为 0.12 秒，单次 17 帧动作约 2 秒
- 拖拽：移动位置
- 右键：重播、打开 Codex、复位或退出

## 项目结构

- `捧腹大笑.gif`：捧腹大笑原始动作
- `Sources/NailongPet/Resources/laugh-hd-sheet.png`：重新生成的高清九宫格动画表
- `Scripts/slice-hd-sheet.py`：将高清动画表切成 9 帧透明 PNG
- `Sources/NailongPet/main.m`：macOS AppKit 桌宠主程序
- `Scripts/build-app.sh`：构建可直接双击运行的 `.app`
