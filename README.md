![Micro Lesson · 微课制作](assets/micro-lesson-overview.png)

# micro-lesson · 微课制作

把课程难点做成短微课。适用于微课选题、分镜、解说词、字幕、静帧视频合成与迁移练习。

## 安装与试跑

Python 3.10+。把本仓库克隆到个人技能目录下的同名子目录，重新加载技能。也可以作为独立脚本使用：

    git clone https://github.com/hanhan761/micro-lesson.git
    cd micro-lesson
    python scripts/build.py examples/example.json demo

输出目录须为新路径。默认生成分镜和 SRT，不含图片。要合成视频，请将自备的 1.png、2.png、3.png 放到 examples/，安装支持 libx264 的 FFmpeg 或运行 python -m pip install imageio-ffmpeg，再执行 python scripts/build.py examples/example.json video-demo --video。用播放器开启字幕。

## 课堂使用

调用示例：用 $micro-lesson 根据我提供的材料讲清力矩和力臂，给出可复核的来源与验收步骤。

1. 明确学生已经会什么、容易错在哪、看完后能独立做什么。优先选一个可以对照的变化。按课程和题目隔离素材，标注教材版本、章节或自编假设，不虚构实验记录。
2. 参考 examples/example.json 写 UTF-8 JSON。先提问，再用对照解释，最后换条件检验。每镜头只呈现一个动作，visual 写画面，speech 写口播，ms 为正整数毫秒。练习和教师答案分开。公式、量纲、受力方向和边界条件由课程教师核验。
3. 在技能根目录用 python scripts/build.py 输入.json 新输出目录 生成 storyboard.md 与 lesson.srt。试读并调整每镜头时长。不要把分镜误报为视频。
4. 如需成片，为每个镜头指定 image（输入文件所在目录或其子目录的 PNG/JPEG），可用顶层 voice 指定整轨配音（WAV/MP3/M4A）。确认素材可用，在同一命令末尾加 --video。使用本地 FFmpeg 或 imageio-ffmpeg。导出 720p 静帧 MP4 和可开关字幕；不生成图片或配音，不附加音乐。配音需事先与时间轴对齐，超出总时长将截断。
5. 从头播放并在手机检查字幕与画面是否同步，逐镜核对图文。让同伴独立完成迁移题，记录错误和修改。交付源稿、字幕、素材说明和实际生成的文件。

## 许可

MIT。示例为自编教学材料。仓库不含课程私有资源或托管服务。
