# 飞书录课转妙记

按上课日期整理分段录像，复用已有妙记，补转缺少的课次，并在个人飞书云盘生成回放索引。每位同学使用自己的账号和云盘空间。

## 接入方式

- **支持 Agent Skills 的客户端**：将整个 [feishu-course-minutes](feishu-course-minutes/) 文件夹放入客户端的技能目录。保留 `SKILL.md`、`scripts/` 和 `references/` 的相对位置。
- **能读取文件和运行本地命令的其他 Agent**：直接让它阅读 [SKILL.md](feishu-course-minutes/SKILL.md) 和[操作手册](feishu-course-minutes/references/usage.md)，在已登录飞书 CLI 的环境中运行脚本。
- **终端**：在仓库根目录或解压后的目录运行下方命令。无需安装 Agent。

## 首次配置

1. 准备 Python 3.9 或以上版本和[飞书官方 CLI](https://github.com/larksuite/cli)，用学院账号登录。下文以 `sii` 为例，请替换为自己的飞书 CLI 配置名。
2. 盘点需要读取课程文件夹、搜索本人妙记的权限。转写和生成索引还需相应的文件读取、个人云盘上传、妙记与文档读写权限。若无法列出目录，可按[手册](feishu-course-minutes/references/usage.md#对账)提供有权查看的文件清单。
3. 合并录像需要 FFmpeg，可使用系统版或在运行脚本的环境中安装 `imageio-ffmpeg`。只做盘点可跳过。

## 录课目录

[上海创智学院课程云盘](https://sii-czxy.feishu.cn/drive/folder/OFa4fYG2ply0p7d0FficHyD6n8b)

默认从学院课程云盘按课名查找录课文件夹。也可用 `--source` 指定其他录课目录。生成的妙记和索引保存在使用者自己的飞书空间。

## 使用示例

> 帮我整理这学期人工智能系统的录课，按上课日期合并视频，生成妙记和回放索引。

也可以直接在终端运行。首次使用执行一次 `init`，后续沿用同一课程代号。

```sh
C="skills/feishu-course-minutes/scripts/course.py"
python3 "$C" init 2026-mlsys --profile sii --course 人工智能系统 --year 2026 --term "2026 秋"
python3 "$C" scan 2026-mlsys
```

确认日期后，再指定需要补转的课次。

> 只补转 9 月 24 日的录课。完成后核验逐字稿和摘要，更新我的个人索引。

个人配置及台账保存在 `~/.local/share/feishu-course-minutes/`。请勿将账号凭据、个人合辑、妙记链接或转写内容提交到仓库。
