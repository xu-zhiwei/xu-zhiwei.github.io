## 更新主页

编辑 `data/` 下的 JSON 文件，运行 `python3 build.py`，将更新后的 `index.html`、`zh.html` 和数据一起提交。只用 Python 标准库。页面可直接打开，无需运行服务器。正文、个人资料和联系方式可分别修改 `index.html` 和 `zh.html`，其中 begin 和 end 注释之间的部分会重新生成。

- `projects.json` 按文件顺序展示科研项目，`title` 和 `funding` 分别填写项目名称和资助信息，中文文案放在 `zh` 字段。
- `publications.json` 按展示顺序排列，前 4 篇默认显示。填写完整作者、会议或期刊名、年份等信息，页面自动生成简短署名和 BibTeX。可选链接字段为 doi、preprint、pdf、poster、code、project。
- 论文添加数字字段 news 后会同时进入动态，数字越小越靠前。录用待刊用 accepted，期刊用 journal。独立动态放在 `news.json`，order 与论文的 news 共用排序，仅显示前 4 条。
- `awards.json` 按文件顺序展示全部奖项。每项依次填写名称、年份和可选的加粗说明。`education.json` 、`internships.json` 和 `visits.json` 中 description 支持可信 HTML 链接。`services.json` 记录学术服务。
- 中文页面共用论文数据，保留原始题名和 BibTeX。经历与独立动态的中文文案放在同一条记录的 `zh` 字段。荣誉、学术服务等译文维护在 `data/zh.json`，英文原文作为键。缺少译文时显示英文。
