# Project 3 · Django 个人博客「校园漫步」

Python 程序设计 Project 3 作业：一个任何人（无需登录）都能阅读的个人博客，登录用户可以写文章，只有作者本人可以修改自己的文章。

> **实验报告**：仓库根目录的 `report.pdf`（7 页：封面 + 正文 5 页 + 批阅页）
> 与 `report/main.tex`（Overleaf / XeLaTeX 源文件、`report/figs/` 插图）；
> 提交说明见 `project3-submit/提交说明.md`。

## 模板风格（参考 Awwwards 获奖 Portfolio 网站）

视觉层按 [awwwards.com/websites/portfolio](https://www.awwwards.com/websites/portfolio/) 的获奖作品重做过，全部纯 CSS 实现，不依赖外网字体/图片：

| 参考的 Awwwards 获奖站点 | 借用的设计语言 |
|---|---|
| **Folio N°4.26**（hmongouachon） | 暖纸色 `#f1efea` / 墨黑 `#181817` 的明暗切换、极细线框、大留白 |
| **The Manor**（jeanmarcledoux） | 墨黑 + 旧金 `#c9a35e` 的夜间主题、衬线大标题 |
| **Matteo Munno - Portfolio**（Roberto Attanasio） | 「Numbered Pages — Sections Set Like a Newspaper」→ 文章列表用 `01 / 02 / 03` 编号 |
| **Phiboux's World**（andy-cinquin） | 背景柔光/星云感（粉紫 + 暖橙径向渐变） |

实现要点：

- **双主题**：右上角 ☾/☀ 按钮切换 `data-theme`，选择存 `localStorage`，刷新后记住。
- **刊头**：`校园漫步 / CAMPUS WALK NOTES`，衬线体 + 大字距。
- **首页**：Issue 号眉题、大号衬线标题「司徒瑞龙的散步笔记」、带编号的文章目录、朱红 `#e8472b` 强调色。
- **详情页**：`JOURNAL ENTRY` 眉题 + 衬线大标题 + 细线分隔 + 宽松行高正文。
- **卡片**：18px 圆角、纸面颗粒噪点（SVG feTurbulence）、双色渐变竖线、大投影。
- 保留所有 Django 模板标签与表单结构（`{% url %}`、`{% csrf_token %}`、`{{ form.as_p }}`），所以 6 项测试和四条权限规则完全不受影响。

> 旧版朴素白卡片模板备份在 `backups_ui/templates_v1/`（已在 `.gitignore` 里忽略，不进仓库）。

## 功能对照作业要求

| 课件要求 | 本项目怎么做的 |
|---|---|
| 首页介绍作者 | `blogs/templates/blogs/home.html` 顶部卡片：姓名、写什么 |
| 任何人免登录读所有文章 | `home` 与 `detail` 视图没有登录限制 |
| 按日期列出全部文章 | `BlogPost.objects.order_by('-date_added', '-pk')` 最新在前 |
| 两篇初始文章 | 已在 `db.sqlite3` 里录入（作者 Mina）：`环湖一圈 · 日落时分`、`西门旁的夜晚`，演示时又加了一篇 `雨后的操场`，共 3 篇 |
| Django 项目 `Blog`、应用 `blogs` | `Blog/` + `blogs/` |
| 模型 `BlogPost`：title / text / date_added / owner | `blogs/models.py` |
| 新建文章表单，owner 设为当前用户 | `new_post` 视图 + `PostForm`，`form.save(commit=False)` 后赋 `post.owner = request.user` |
| 编辑表单，修改同一条记录 | `edit_post` 视图，`PostForm(request.POST, instance=post)` |
| 游客不能新建/编辑 | `@login_required` + `LOGIN_URL`，跳转到 `/accounts/login/` |
| 登录用户能发布并编辑自己的文章 | Mina 发布后 `owner=Mina`，可以改自己的标题 |
| 别的账号不能编辑别人的文章 | `edit_post` 里 `post.owner != request.user` 直接返回 403 |

## 路由

| 路径 | 视图 | 谁可以用 |
|---|---|---|
| `/` | `home` | 任何人 |
| `/posts/<pk>/` | `detail` | 任何人 |
| `/posts/new/` | `new_post` | 登录用户 |
| `/posts/<pk>/edit/` | `edit_post` | 仅该文章作者 |
| `/accounts/login/`、`/accounts/logout/` | Django 自带 auth 视图 | — |
| `/admin/` | 管理后台 | 管理员 Mina |

## 本机运行

```powershell
cd project3-blog
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
# 打开 http://127.0.0.1:8000
```

重新建环境时：

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

## 演示账号（写在报告里，老师复现时用）

| 用户名 | 密码 | 身份 |
|---|---|---|
| `Mina` | `pass1234` | 两篇初始文章的作者；也是超级管理员（可进 `/admin/`） |
| `Kai` | `pass1234` | 普通账号，用来演示「不能编辑 Mina 的文章」 |

## 自动化测试

```powershell
.venv\Scripts\python.exe manage.py test blogs -v 2
```

共 6 项，覆盖课件第 4 页的访问规则：

- 游客读首页、详情 → 200
- 游客访问 `/posts/new/`、`/posts/1/edit/` → 302 跳登录
- 登录用户发布 → owner 自动为当前用户，并重定向到新文章
- 作者改自己的文章 → 标题更新，pk 与 owner 不变
- 非作者打开/提交编辑 → 403，数据库内容不变
- 标题留空 → 200 带错误提示，数据库保持旧值
- 首页最新文章排在前面

## 目录结构

```
project3-blog/
├── manage.py
├── requirements.txt
├── db.sqlite3                      # 含 3 篇文章 + Mina/Kai 两个账号
├── Blog/                           # Django 项目
│   ├── settings.py                 # INSTALLED_APPS 加了 'blogs'；登录/退出跳转
│   └── urls.py                     # admin + accounts + blogs
├── blogs/                          # 应用
│   ├── models.py                   # BlogPost
│   ├── forms.py                    # PostForm（fields=title,text）
│   ├── views.py                    # home / detail / new_post / edit_post
│   ├── urls.py                     # 四条应用路由，app_name='blogs'
│   ├── admin.py                    # 注册 BlogPost
│   ├── tests.py                    # 6 个访问规则测试
│   ├── migrations/0001_initial.py
│   └── templates/
│       ├── blogs/base.html         # 导航、登录/退出按钮、公共样式
│       ├── blogs/home.html         # 自我介绍 + 文章列表
│       ├── blogs/detail.html       # 文章全文 + 编辑按钮（仅作者可见）
│       ├── blogs/edit_post.html    # 新建 / 编辑共用的表单页
│       ├── registration/login.html # 登录页
│       └── 403.html                # 「你没有权限编辑这篇文章」页面
└── screenshots/                    # 报告用的实测截图（Awwwards 风格新版）
    ├── 01_home.png                 # 游客首页：刊头 + 编号文章目录（3 篇）
    ├── 02_guest_detail.png         # 游客读文章全文（没有编辑按钮）
    ├── 03_guest_edit_redirect.png  # 游客访问编辑地址 → 跳到登录页
    ├── 04_author_edit_saved.png    # 作者 Mina 看到「编辑这篇文章」按钮
    ├── 05_kai_edit_403.png         # Kai 访问 Mina 文章的编辑页 → 403
    └── 06_home_dark.png            # 深色主题首页（点右上角 ☾ 切换）
```

## 截图与报告证据

| 课件要求 | 对应截图 / 验证 |
|---|---|
| 公开首页 + 带日期的文章 | `screenshots/01_home.png`（`manage.py test` 也验证了排序） |
| 作者保存自己的修改 | `screenshots/04_author_edit_saved.png` + `test_logged_in_user_can_publish_and_author_can_edit` |
| 其他账号尝试同样编辑被拒 | `screenshots/05_kai_edit_403.png` + `test_other_user_cannot_edit_but_can_read` |

---

> 下次交报告时记得：把 `.venv/` 和 `db.sqlite3` 的取舍写清楚（`.venv/` 不进 git；`db.sqlite3` 可以进 git 让老师直接打开有两篇文章的版本，或者让老师按 README 自己建）。
