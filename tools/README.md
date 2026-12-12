# 发布前静态检查

在仓库根目录使用 Python 3.9 或更新版本运行。

```sh
python3 -m venv /tmp/zhiheng-validate
/tmp/zhiheng-validate/bin/python -m pip install -r tools/requirements.txt
/tmp/zhiheng-validate/bin/python tools/validate.py
```

工具检查公开文件清单、YAML、运行时引用、Markdown 本地文件链接、旧命名和常见密钥形态。生成安装 ZIP 时将输出放在公开仓库之外，文件名需尚未占用。

```sh
/tmp/zhiheng-validate/bin/python tools/validate.py --skill-zip ../zhiheng-v0.2.0-beta.1-skill.zip
```

检查范围是仓库当前文件。版权、隐私上下文、模型行为和远端发布另行审查。
