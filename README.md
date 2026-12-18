# 量化工具箱

[![Deploy to GitHub Pages](https://github.com/sosoyososo/simple-web-tool/actions/workflows/pages.yml/badge.svg)](https://github.com/sosoyososo/simple-web-tool/actions/workflows/pages.yml)

纯前端静态站点，作为各个独立网页工具的统一入口。没有后端、没有构建步骤，所有内容都能直接在浏览器里运行。

**在线演示：<https://sosoyososo.github.io/simple-web-tool/>**（点击即可打开）

## 本地预览

任意静态文件服务器即可，例如：

```bash
python3 -m http.server 8000
```

然后打开 <http://localhost:8000/>。

> 直接双击 `index.html` 用 `file://` 打开时，浏览器可能阻止 `tools.json` 的读取，因此推荐用上面的方式启动本地服务。

## 现有工具

| 工具 | 分类 | 说明 |
| --- | --- | --- |
| [K 线查看器](tools/ohlcv-viewer.html) | 行情可视化 | 导入 CSV / JSON 行情，查看日线、周线、月线蜡烛图 |
| [价格概率分布分析](tools/price-probability.html) | 概率统计 | 统计各价位出现天数的占比并多视图展示 |
| [CSV 预览与编辑](tools/csv-editor.html) | 文件工具 | 新建或上传 CSV，预览 / 编辑切换，增加行、列、修改单元格并随时下载 |
| [破壁机食谱速查（三页食谱）](tools/recipe-viewer.html) | 生活工具 | 3 页食谱拍照整理为可搜索/筛选/排序的本地工具，含卡片、详情、步骤专注、食材清单视图 |

**CSV 预览与编辑**是一个自包含单文件网页：可双击用 `file://` 打开，也可从本入口点击打开。编辑模式下点击列头 / 行号或在「位置」里填序号即可指定位置，插入或删除行 / 列；拖动列头与行号旁的 ⠿ 手柄可调整行、列顺序。「单元格尺寸」决定每个单元格显示多大，与窗口大小无关：选「等宽等高」时按固定列宽 / 行高显示；选「按内容」时按文字长度与换行估算列宽、行高，并可用最小 / 最大列宽、最小 / 最大行高限制，避免某个大内容把单元格撑得过宽过高（超出部分在单元格内滚动），输入时尺寸会实时更新，编辑模式用多行输入框显示内容。内容区可用「⛶ 全窗口」进入沉浸式全屏（优先浏览器全屏，表格区铺满屏幕），用「退出全屏」或 Esc 恢复，编辑和只读模式都支持。当前内容会自动保存在本机浏览器（localStorage），刷新后继续存在，直到点「重新开始」清空。只处理逗号分隔、引号转义的纯文本 CSV（支持单元格内含逗号、引号、换行），不做公式、样式、排序筛选、多工作表或 xlsx。上传的文件下载时保持原文件名不变；新建的文件默认 `data.csv`，文件名可以在页面上修改。所有数据只在浏览器本地处理。

## 目录结构

```
add_tool.py         添加新工具的命令行脚本（推荐入口，见下）
index.html          入口页面（分类、搜索、标签筛选都在这里）
assets/site.css     样式
assets/site.js      读取 tools.json 并渲染卡片、处理筛选
tools.json          工具清单（名称、简介、分类、标签、链接等）
tools/*.html        各个独立的纯前端工具页面
data/               可选的示例 CSV 数据
.github/workflows/  GitHub Pages 自动部署
```

## 添加一个新工具（推荐：使用 add_tool.py）

`add_tool.py` 会把网页复制进 `tools/` 并自动更新 `tools.json`，无需手动改代码。要求 Python 3（仅标准库，无额外依赖）。

```bash
# 从本地 HTML 文件添加
./add_tool.py ./my-tool.html \
  --name "我的工具" \
  --description "一句话简介，会显示在卡片上并参与搜索" \
  --category "行情可视化" \
  --tags "K线,图表,A股" \
  --icon chart \
  --badge "新"

# 从 URL 下载并添加
./add_tool.py https://example.com/some-tool.html \
  --name "在线工具" --description "简介"

# 页面已经在 tools/ 里，只注册不复制
./add_tool.py --link-only tools/existing.html \
  --name "已有工具" --description "简介"
```

运行 `./add_tool.py --help` 查看全部参数。

**参数说明**

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `source`（位置参数） | 是 | 本地 HTML 文件路径或 `http(s)://` URL；`--link-only` 时传 `tools/` 下的相对路径 |
| `--name` | 是 | 显示名称；与已有工具重名会报错 |
| `--description` | 是 | 简介，参与搜索 |
| `--category` | 否 | 分类名称，生成分类筛选按钮 |
| `--tags` | 否 | 标签，多个用英文或中文逗号分隔，自动生成标签筛选按钮 |
| `--id` | 否 | 唯一标识；省略时由名称自动生成；与已有 id 冲突会报错 |
| `--icon` | 否 | `chart` / `bars` / `tool`，默认 `tool` |
| `--badge` | 否 | 卡片标题旁的小角标，如“常用”“新” |
| `--target-name` | 否 | 复制到 `tools/` 时使用的文件名，默认沿用源文件名 |
| `--link-only` | 否 | 只注册、不复制文件（页面须已存在于 `tools/`） |
| `--force` | 否 | 允许覆盖 `tools/` 下已存在的同名文件 |

**冲突检测**：脚本会在写入前检查三项——名称是否重复、id 是否重复、URL 是否已被注册；检测到冲突时直接报错退出，不会修改任何文件。若目标 HTML 文件已存在且不是注册过的，也会拒绝覆盖（除非加 `--force`）。

添加成功后刷新首页即可看到新入口；提交后 GitHub Actions 自动发布。

## 手动添加（原理说明）

若想了解清单格式，或不用脚本手工编辑，可以按下面方式操作：

1. 把工具页面（一个自包含的 HTML 文件，或一个带 `index.html` 的子目录）放进 `tools/`。
2. 在 `tools.json` 的数组里追加一条记录：

```json
{
  "id": "my-tool",
  "name": "工具名称",
  "description": "一句话简介，会出现在卡片上并参与搜索。",
  "category": "分类名称",
  "tags": ["标签1", "标签2"],
  "url": "tools/my-tool/index.html",
  "icon": "chart",
  "badge": "可选角标"
}
```

字段说明：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `id` | 是 | 唯一标识 |
| `name` | 是 | 工具名称 |
| `description` | 是 | 简介，参与搜索 |
| `category` | 否 | 分类，用于分类筛选按钮 |
| `tags` | 否 | 标签数组，支持按标签筛选 |
| `url` | 是 | 相对路径，建议放在 `tools/` 下 |
| `icon` | 否 | `chart` / `bars` / `tool`，缺省为 `tool` |
| `badge` | 否 | 卡片标题旁的小角标，如“常用” |

3. 刷新页面即可看到新入口；提交后 GitHub Actions 会自动发布。

## 发布到 GitHub Pages

本仓库已启用 Pages，站点地址：<https://sosoyososo.github.io/simple-web-tool/>

1. 仓库 **Settings → Pages → Build and deployment**，Source 选择 **GitHub Actions**（已配置）。
2. 每次推送到 `main` 分支，`.github/workflows/pages.yml` 会自动部署。
3. 页面内所有资源都使用相对路径，因此带仓库子路径也能正常访问。

仓库 About 建议填写：

- Description：`量化工具箱：K 线、价格概率、CSV 预览与编辑等纯前端网页工具的统一入口`
- Website：`https://sosoyososo.github.io/simple-web-tool/`
- Topics：`quant`, `trading`, `kline`, `stock`, `static-site`
