# Icons

可复用的工具和文件类型图标库。消费项目专有的 `app` 图标、Logo、原稿及历史文件由各自项目维护，不放入本仓库。

## 正式 Logo

2026-10-30 确认采用 V15：黄色边框立方体，蓝色顶部为朝下笔尖、红色左侧为网格、绿色右侧为设置齿轮。

- [可编辑 SVG](source/logos/logo.svg) 为正式矢量源；[透明 PNG](source/logos/logo.png) 为对应的 1254×1254 原尺寸成品。
- 黑白版：[SVG](source/logos/logo-bw.svg) / [PNG](source/logos/logo-bw.png)，黑色框架、白色面、黑色图标，透明背景，1254×1254；几何与正式彩色版一致。
- 外部对比参考：[AllOmnitools 图标](source/logos/references/allomnitools-icon-512.png)，来源 [allomnitools.com](https://allomnitools.com/)，仅用于视觉比较。
- `source/logos/history/cube-v15.*` 保留为已确认版本记录，V7、V8 备选也统一归档在 `source/logos/history/`；后续修改以 `logo.svg` 为入口，并同步导出 `logo.png`。
- 此目录维护图标库自身的品牌 Logo，不属于工具或文件类型图标，不纳入通用图标 manifest；gallery 左上角和浏览器标签页使用正式 Logo。Windows 使用 `preview.lnk` 启动本地预览，其快捷方式图标来自根目录 `favicon.ico`。

## 目录

- `source/tools/`、`source/files/`：高分辨率透明 PNG。
- `source/svgs/tools/`：工具图标的纯矢量 SVG。
- `source/svgs/files/`：120个文件类型图标的纯矢量 SVG，标签已转为路径。
- `24/`、`30/`、`36/`、`48/`：各尺寸的工具及文件类型 PNG。
- `manifest.json`：图标名称、用途和统一绘制参数。
- `gallery.html`：浏览器直接打开的本地图标总览。
- `scripts/`：生成工具和文档边框模板。
- [DESIGN.md](DESIGN.md)：现行样式、分组规则、创建流程与验收要求；新增时从“新增图标统一入口”开始阅读。
- [AGENTS.md](AGENTS.md)：供 AI 助手自动读取的仓库维护指引。

## 文件名前缀

目录保持平铺，文件统一采用 `家族前缀-名称`，例如 `video-mp4.png`、`file-copy.svg`。
分类前缀使用容易辨认的英文短词或常见缩写。
同一图标的 SVG、源 PNG 和四档 PNG 使用相同文件名，按文件名排序即可聚合同类资源。

| 目录 | 前缀与分类 |
| --- | --- |
| files | `doc` 文档、`sheet` 表格、`slide` 演示、`image` 图片、`audio` 音频、`video` 视频、`live` 流媒体与链接、`pack` 压缩与镜像、`code` 代码与配置、`data` 数据库、`app` 程序与系统、`other` 通用 |
| tools | `view` 界面与操作、`frame` 圆框与方框、`chart` 图表与指标、`file` 文件与书本、`media` 播放与媒体、`user` 人物与联系、`net` 网络与安全、`edit` 文字与编辑、`sys` 系统与模块 |

`manifest.json` 中的 `name` 为当前前缀后的名称，`group` 为当前家族前缀，`source` 和 `vector_source` 记录正式文件路径。工具迁移前的名称在适用时保留为 `legacy_name` / `legacy_stem`，供搜索、旧命令参数及预览选择迁移使用。
例如 `mp4` 对应 `source/files/video-mp4.png`，命令行仍使用 `--names mp4`。
工具图标若有同名操作（例如下载），渲染时用完整文件名区分：`--names media-download file-doc-download`。
此次文件名迁移后，消费项目更新资源时需要同步调整路径映射。

## 工具图标家族命名迁移（2026-11-03）

已将用户确认的单目录预览命名应用于正式 `tools/` 资源：SVG、384px 源图及四档 PNG 使用同一新文件名，目录仍保持平铺。图形内容、尺寸和输出档位不变；文件类型资源不参与本次迁移。旧名到新名见 [tool-name-migration.json](tool-name-migration.json)，外部项目应按该表同步引用路径。`families/` 预览、分类副本和导出脚本已撤除，正式 `tools/` 为唯一资源入口。

角标的固定位置、尺寸、避让与例外属于核心约束，详见 [DESIGN.md：角标核心约束](DESIGN.md#角标核心约束现行2026-11-03)。生成器和成品测试共同校验，新增组合必须进入共享入口。

整体观感还须遵循 [DESIGN.md：整体视觉协调核心约束](DESIGN.md#整体视觉协调核心约束现行2026-11-03)，通过同组、跨组和四档原生尺寸的并排视觉验收。

## 生成

```powershell
python -m pip install -r requirements-dev.txt
python scripts/build_badge_icons.py
python scripts/build_file_icons.py
python scripts/build_list_icons.py
python scripts/build_circle_control_icons.py
python scripts/build_control_icons.py
python scripts/build_chevron_icons.py
python scripts/render_tool_icons.py --all
python scripts/render_tool_icons.py --names bell save glossary
python scripts/render_file_icons.py --all
python scripts/render_file_icons.py --names pdf mp4 m3u8
python scripts/render_file_icons.py --render-only --all
python scripts/update_gallery.py
```

建议 Python 3.10 或更高版本。重建文件SVG时默认使用 Windows 的 Segoe UI Semibold，其他环境通过 `--font` 指定字体文件。SVG内保存字形路径，查看不依赖字体；仅从现有SVG重新导出PNG可用 `--render-only --all`（或 `--render-only --names pdf`），无需字体文件。生成依赖不属于消费项目的运行时依赖。

工具图标 `file-doc-new` 使用 `source/svgs/tools/file-doc-new.svg` 作为矢量源。修改或重建新建文件图标时运行 `python scripts/render_file_icons.py --names new`，同步生成工具与文件组的 PNG。

文档基底 `source/svgs/tools/file-doc.svg` 是 `file-doc-new`、`file-doc-search` 和 `file-doc-download` 的共享主体。先运行 `python scripts/build_file_icons.py` 由基底生成 `file-doc-new.svg`，再运行角标与 PNG 渲染脚本；文件类型图标通过 `render_file_icons.py` 复用同一文档框体规范。

文件类型通过 `render_file_icons.py` 继承清单中的底色、标签及排版参数，生成完整SVG，再逐档直接渲染PNG。标签两侧的缺口切在矢量边框上，不使用位图遮罩或嵌入图片。`other-new.svg`复用工具`file-doc-new.svg`，保留无色圆、无格式标签的特殊造型。重建SVG会更新`vector_source`与排版记录，随后运行`update_gallery.py`同步离线图集；只导出PNG不会修改清单。

搜索、放大、缩小共用 `scripts/icon_templates/magnifier.svg`；调整模板后先运行 `python scripts/build_magnifier_icons.py`，再重建7个搜索角标、渲染对应PNG。角标与独立图标的模板关系及最新参数见 DESIGN.md 的“放大镜家族统一”。

右下附加标记的尺寸与断口由 `scripts/build_badge_icons.py` 维护。调整主体或标记后先运行该脚本，再渲染 PNG；可用 `--names user-send-code sys-map-code` 仅重建指定 SVG。完整范围和尺寸见 [BADGE-AUDIT.md](BADGE-AUDIT.md)。

两行/三行方块、圆圈、数字及任务列表共用 `scripts/build_list_icons.py` 的布局参数。调整这一组时先运行该脚本，再运行 `python scripts/render_tool_icons.py --names view-list-square-two view-list-square batch list-circle-two list-circle view-list-ordered`，同步全部6个图标。`view-list-bullet`按用户要求保留原布局，不由该脚本覆盖；规范见 [DESIGN.md](DESIGN.md)。

## 使用

### 本地实时预览

双击仓库根目录的 `preview.cmd`，或在终端运行：

```powershell
python scripts/preview_server.py
```

启动后自动打开 `http://127.0.0.1:8765/gallery.html`，按 Ctrl+C 停止。只需 Python 标准库，无需安装前端依赖。端口被占用时可添加 `--port 8766`；不自动打开浏览器可添加 `--no-browser`。

- 按分类、用途和名称筛选图标，列表与对比区均可选择24、30、36、48px对应导出PNG，或原图（384px）。
- 点击图标加入并排对比（不限制数量），顶部按所选尺寸预览，同时查看四档实际尺寸和24px工具栏效果；“人物组”可直接对比 user、contact、users。通过对比区的“对比尺寸”统一切换24、30、36、48px或原图（384px），默认为48px；尺寸和来源在图下标注，不放大小尺寸PNG。
- 拖动对比卡片左上角的手柄，或用卡片右上角的前移/后移按钮调整顺序；下方工具栏也可直接拖动图标排序，与上方卡片同步，刷新后保留。
- 切换白色、浅灰、深色及透明棋盘背景，打开画布边界与中心线，检查留白、居中及视觉重量。深色背景不会反转图标颜色。
- PNG 模式查看各档成品，SVG 模式直接查看源文件；没有 SVG 的图标使用 PNG。PNG 更新需先运行对应的图标生成脚本，预览工具不修改或自动生成图标。
- 服务约每1.5秒检查资源变化并刷新，保持搜索、选中图标和预览设置。修改 manifest 后服务会直接读取新清单；交付前仍需运行 `python scripts/update_gallery.py` 同步离线图集。

也可以直接打开 `gallery.html` 使用离线预览，此时不自动检查文件变化，点击“刷新资源”重新加载图片。原生尺寸指 CSS 像素，查看时将浏览器缩放设为100%，系统DPI缩放仍由浏览器处理。

消费项目只复制实际需要的 source PNG 和 24、30、36、48 四档 PNG，并维护自己的资源映射。例如 downloader 只保留运行时使用的通用资源副本，其专属应用图标与历史素材始终留在 downloader 内。

## 测试

在仓库根目录运行 `python -m unittest discover -s tests -v`。

## 布局与安全分组（2026-11-03）

从 `sys` 拆出 `layout` 9图（侧栏、面板、分栏、网格和菜单）、`security` 12图（钥匙、锁、密码、盾牌及其变体），`sys` 剩63图。SVG及五档PNG保持原内容，仅更改家族前缀，仍位于平铺的tools目录。旧名到当前名称见 `tool-name-migration.json`；清单的 `legacy_stem` / `legacy_stems` 保留历次名称，支持旧名搜索、预览选择恢复和渲染命令，外部消费项目须更新实际资源路径。

## 列表与布局、网络与安全合并（2026-11-03，现行）

工具现分10类。原list的7图并入layout（共16图），统一以view-list及layout-list-*命名；security的12图并入net（共31图），保留key/lock/password/shield及其变体后缀。页面显示“布局与列表”“网络与安全”。所有资源仍位于原tools目录，SVG和五档PNG仅重命名，内容不变；历次名称映射及搜索别名保留。此节覆盖上一节独立security分组说明。

图表统一归 `chart`（图表与指标），显示名称描述图形本身；manifest的keywords保留业务用途及“柱形与指标、趋势与波形、占比”系列词，供预览搜索，不另拆目录。

## 界面与操作统一前缀（2026-11-03，现行）

原arrow的36图与layout的16图合并为view，共52图；工具现分9类。方向及环形等箭头采用view-arrow-*，勾叉为view-check/close，布局为view-sidebar-*、view-panel-*、view-grid等，列表为view-list及view-list-*。所有SVG及五档PNG保持原内容并统一前缀，仍位于原tools目录。页面显示“界面与操作”；旧名称映射、旧名搜索和预览已选项恢复保留，外部项目按迁移表更新资源引用。本节覆盖此前独立arrow/layout分组说明。

## 成套系列命名（2026-11-03，现行）

保持9个大类、单层tools目录。文件名采用“分类-系列-变体”，独立图标不强加系列；按名称排序即可聚集共同主体或明确配对的图标。

| 大类 | 主要系列 |
| --- | --- |
| media | play 播放控制、monitor 显示器、task 托盘任务、volume 音量、camera 摄像 |
| sys | server 服务器、search 搜索缩放、star 星芒、mode 明暗模式、bell 铃铛、lightbulb 灯泡、location 位置、extension 扩展、calendar 日历 |
| net | lock 锁与解锁、key 钥匙、password 密码、shield 盾牌、globe 地球、link 链接 |
| file | doc 折角文档、folder 文件夹、book 书本、copy 复制、print 打印、clipboard 剪贴板、layer 叠层（single/stack/compress/extract） |
| user | avatar 头像、auth 登录退出、gender 性别、chat 会话与消息、call 通话、send 发送、support 客服、thumbs 反馈；邮件、手机、身份卡及分享独立保留 |
| edit | pencil 铅笔及编辑框、text 文字处理、case 大小写、align 对齐、format 格式、quote 引号 |
| frame | circle 圆框、square 方框、plain 无框；带方框的加减组合归square-change |
| view | arrow 箭头、list 列表、sidebar 侧栏、panel 面板、grid 网格；四向箭头four-in/out、全屏fullscreen/ fullscreen-exit采用共同系列词 |
| chart | bar 柱形及条形；其他图表沿用既有名称和系列检索词 |

本轮只整理25个名称（含对应SVG和五档PNG），几何、尺寸和描边均不变。显示器系列仅命名归并，保持用户确认的成品尺寸。旧名仍可搜索和用于渲染命令；外部项目需按迁移表同步路径。

折角文档统一采用file-doc、file-doc-new/search/download/guide，继续归file大类。文件类型的共用边框模板路径同步为source/svgs/tools/file-doc.svg；特殊文件类型other-new仍保留原文件名，渲染器同步对应工具file-doc-new。

补充整理：粘贴/评测归file-clipboard-paste/review，运行调试归sys-debug-start，编辑框归edit-pencil-frame/simple；更多、筛选、外链、点击归view-more/filter/external/click。原成品内容不变，工具仍9类，view现56图、sys现57图。

工具预览导航按常用操作到系统功能排列：界面与操作、文字与编辑、圆框与方框、文件与书本、播放与媒体、图表与指标、人物与联系、网络与安全、系统与模块。此顺序仅用于页面导航，文件命名和文件类型分组顺序保持原样。

新增通用指标与操作：chart-percent（百分比）、chart-gauge（仪表盘）、file-invoice（账单）、sys-cost（费用）、view-batch（批处理）、sys-deploy（部署）、sys-monitor-alert（监控告警）及sys-tune（调优）。可通过 `python scripts/build_business_icons.py` 重建这八图SVG，再用现有render_tool_icons渲染；用量、额度管理、模型部署、批量推理等业务词保留在搜索关键词中。

分类列表中的图标名称支持直接拖选或双击选中，再按Ctrl+C复制名称（例如sys-space）。点击图形区域加入或移出对比；选取名称不触发对比选择，也不打断文字选区。对比卡片不增加复制按钮。

横向面板与完整方框采用DESIGN.md末尾“面板与方框整体视觉尺度调整”的最新尺寸。面板共享尺寸见scripts/panel_geometry.py；内部符号保留自身比例，角标主体变化后由共享生成器重算避让，不能随框体缩放角标。

对比区支持“仅工具栏”：隐藏大图与四档样本，保留紧凑的24px工具栏，选中模式会记住。再次点击恢复完整对比，已选图标和顺序不变；工具栏支持拖动排序，聚焦图标后也可用左右键排序、Delete移除。工具栏图标放不下时自动换行，不需要横向滚动；拖动及键盘排序在换行后继续有效。

四角边框（全屏、退出全屏、文字截取、扫描）、四向箭头及方框登录/退出通过 `python scripts/build_frame_actions.py` 共同生成，保持框体、配对方向、镜像及有效描边一致；尺寸采用DESIGN.md“工具栏稀疏操作图标视觉补偿”的最新记录。
