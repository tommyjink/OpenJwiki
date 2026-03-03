# OpenJwiki
A opensource wiki system based on python Flask.

## ZH-CN中文

一个开源wiki系统，基于python flask，支持异步访问，可以实现Markdown文档展示，角色AI智能体等等。

> 为什么写这个项目？
> 本来写给自己机房玩的，现在把他开源了。

### 部署说明：

- 环境：python3.2(os,platform,markdown,asyncio,aiofiles,quart,openai)

- 部署步骤：使用git拉取本项目至项目文件夹，配置所有库，编辑python文件中的以下部分：

```
WIKI_DIR = r"WINDOWS DIR" if platform.system()=='Windows' else r"MACDIR"
OPENAI_API_KEY = "YOUR API KEY"
OPENAI_BASE_URL = "BASE URL"
OPENAI_MODEL = "MODEL NAME"
```

- 将文档以.md格式存放在 `WINDOWS DIR` 下，将prompt以.txt格式存放在 `WINDOWS DIR` 下。

- 启动指令 `python app.py` 或 `python3 app.py`

### 自定义说明

在templates文件夹下存放了所有网页、样式有关文件，请自行修改！

