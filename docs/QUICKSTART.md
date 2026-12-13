# 快速入门

## 1. 安装知衡

从 [GitHub 预发布页面](https://github.com/yier-lau/zhiheng/releases/tag/v0.2.0-beta.1) 下载 `v0.2.0-beta.1` 的源码归档或 `zhiheng-v0.2.0-beta.1-skill.zip`。

- 从源码归档取出 `skills/zhiheng/`。从独立 ZIP 取出顶层 `zhiheng/`。
- Codex 项目安装时，复制整个目录到项目的 `.agents/skills/zhiheng/`。检查 `.agents/skills/zhiheng/SKILL.md` 和同级的 `references/`、`templates/`。
- Claude Code 项目安装时，文档所列路径为 `.claude/skills/zhiheng/`，调用方式为 `/zhiheng`。实际测试状态见 [TESTING](../TESTING.md)。
- 其他实现请查宿主文档，确认它支持 Agent Skills 和本地相对引用。若已有旧版，先把旧目录备份到宿主搜索范围以外，再安装本版。

从仓库根目录手动复制到另一个现有 Codex 项目的示意命令。将第一行换成实际项目路径，命令会在已存在目标时停止。

```sh
project=/path/to/your/project
target="$project/.agents/skills/zhiheng"
if [ -d "$project" ] && [ ! -e "$target" ] && [ ! -L "$target" ]; then
  mkdir -p "$(dirname "$target")" && cp -R skills/zhiheng "$target"
else
  printf '%s\n' '检查项目路径，或先把现有 Skill 备份到搜索目录之外。'
fi
```

## 2. 确认发现与调用

开一个以目标项目为工作目录的新会话。Codex CLI 可以输入 `$` 选择 `zhiheng`，或在能选择 Skill 的界面选中知衡。试着发送：

> 使用知衡，给我第二意见。改版后两周内预约变多了，我想把所有老客户都切换到新版。这里最值得验证的前提是什么？

找不到时先检查目录名和 `SKILL.md` 层级，再用新会话重试。仅移除安装的 `zhiheng/` 目录即可停用本地副本。如宿主配置了其他安装作用域，有同名项时请检查其来源。

## 3. 首次欢迎与开始

无具体任务地选择知衡、输入 `$zhiheng` 或发送「启动知衡」，可以进入欢迎介绍与可选的对话入口。直接发送具体问题时无需经过欢迎步骤。输入「介绍一下知衡」可再次查看介绍；输入「作者是谁」可以查看公开作者信息。引导随宿主实际触发情况而定，不依赖跨会话追踪。

## 4. 继续对话

可以补充你已掌握的情况，也可以直接说「先给我结论」「这个前提不成立」或「到这里停止」。更多入口见 [使用指南](USAGE.md)。

参考 [Agent Skills 规范](https://agentskills.io/specification)、[Codex 构建 Skills 文档](https://learn.chatgpt.com/docs/build-skills)、[Claude Code Skills 文档](https://code.claude.com/docs/en/skills)。
