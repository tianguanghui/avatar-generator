# Avatar Generator

在本地生成纯色文字头像。支持中文、英文字母和数字，最多保留 8 个字符，支持自动排版和手动换行。默认生成 512 × 512 px 的绿色背景、白色文字 PNG，可自定义尺寸、颜色、字体和输出路径。

## 安装

需要 Python 3.9 或以上版本、Pillow，以及覆盖所需字符的字体。工具优先适配 macOS，也会在 Linux 和 Windows 上查找常见中文字体。

```sh
git clone git@coding.jd.com:xtbg/avatar-generator.git ~/diy_script/avatar-generator
cd ~/diy_script/avatar-generator
python3 -m pip install -r requirements.txt
```

## 使用

在工具目录运行以下命令，即可在当前目录生成 `avatar.png`。成功后终端会打印图片的绝对路径。

```sh
python3 generate_avatar.py "研发中心"
```

也可直接运行 `./generate_avatar.py "研发中心"`。用 `--help` 查看完整参数。

| 参数 | 用途 | 默认值 |
| --- | --- | --- |
| `text` | 头像文字，必填 | — |
| `-o` / `--output` | 输出 PNG 文件路径 | `avatar.png` |
| `-s` / `--size` | 正方形图片的边长，单位为像素 | `512` |
| `-b` / `--bg` | 背景颜色 | `#20C770` |
| `-c` / `--color` | 文字颜色 | `#FFFFFF` |
| `-f` / `--font` | 自定义字体文件路径 | 自动检测 |
| `-h` / `--help` | 显示帮助 | — |

```sh
python3 generate_avatar.py "研发中心" -b "#1677FF"
python3 generate_avatar.py "研发中心" -b "#FFD666" -c "#333333"
python3 generate_avatar.py "移动研发中心" -s 256 -o team.png
python3 generate_avatar.py "移动客户端研发中心"
python3 generate_avatar.py '移动客户端\n研发中心'
python3 generate_avatar.py "Team42" -o /tmp/team.png
```

其他 Python 脚本也可从工具目录导入 `from generate_avatar import generate_avatar`。调用 `generate_avatar("研发中心", output="team.png", size=256)` 会保存图片并返回绝对路径。

## 文字排版

过滤空格和制表符等空白后，最多保留前 8 个字符。输入字面量 `\n` 或实际换行可按指定位置分行，空行会跳过。没有手动换行时按下表排版。每行水平居中，文字块整体垂直居中，文字绘制区域限制在图片宽高的 85% 以内。

| 字符数 | 各行字符数 |
| --- | --- |
| 1～3 | 单行 |
| 4 | 2 + 2 |
| 5 | 3 + 2 |
| 6 | 3 + 3 |
| 7 | 4 + 3 |
| 8 | 4 + 4 |

例如，“移动客户端研发中心”默认显示为“移动客户”和“端研发中”。输入 `'移动客户端\n研发中心'` 时，显示为“移动客户端”和“研发中”。

## 自定义字体

macOS 优先查找苹方简体半粗字形（PingFang SC Semibold），Linux 优先查找 Noto Sans CJK，Windows 优先查找微软雅黑。也可指定本机字体文件，例如：

```sh
python3 generate_avatar.py "研发中心" -f "/path/to/font.ttc"
```

## 常见问题

- **提示找不到字体，或汉字显示为方框。** 安装覆盖所需字符的中文字体，或通过 `--font` 指定对应的字体文件。
- **颜色参数被 shell 截断。** 给带 `#` 的颜色值加引号，例如 `-b "#1677FF"`。
- **无法写入输出文件。** 检查输出路径的父目录是否存在，以及当前用户是否有写权限。已有同名文件会被覆盖。
- **提示尺寸太小或文字为空。** 增大 `--size`，并确保输入至少有一个非空白字符。
