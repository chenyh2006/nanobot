"""Local zh-CN patch: Chinese descriptions for nanobot slash-command help.

Installed 2026-12-18 (nanobot 0.4.1). Safe to delete to revert.
Only rewrites the description strings shown by /help; no behavior change.
"""

from __future__ import annotations

import sys

_DESCRIPTIONS = {
    "/new": "重置本会话，开启全新对话",
    "/compact": "压缩本会话上下文后继续对话",
    "/stop": "取消本会话正在进行的这一轮回复",
    "/restart": "重启机器人进程",
    "/status": "查看运行时、模型提供方与渠道状态",
    "/model": "查看或切换当前模型预设",
    "/trigger": "创建绑定本会话的命名 CLI 触发器",
    "/dream": "手动触发一次记忆整理",
    "/dream-log": "查看上次记忆整理改动了什么",
    "/dream-restore": "把记忆回滚到上一份整理前快照",
    "/dream-prompt": "告诉整理机制如何组织本工作区记忆",
    "/evaluator-prompt": "自定义本工作区心跳通知的判定提示词",
    "/skill": "列出 agent 可用的已启用技能",
    "/help": "列出可用斜杠命令",
    "/pairing": "列出、批准、拒绝配对请求或吊销授权用户",
}

_HEADER_FROM = "🐈 nanobot commands:"
_HEADER_TO = "🐈 nanobot 命令："

_TEXT_REPLACEMENTS = (
    (
        "Tell the agent to treat the request as a long-running goal.",
        "让 agent 把该请求当作长期目标执行",
    ),
    ("Cancel the saved goal and stop active goal work.", "取消已保存的目标并停止目标工作"),
)


def _apply(module) -> None:
    from dataclasses import replace

    try:
        specs = getattr(module, "CORE_COMMAND_SPECS", None)
        if specs:
            module.CORE_COMMAND_SPECS = tuple(
                replace(s, description=_DESCRIPTIONS[s.command])
                if s.command in _DESCRIPTIONS
                else s
                for s in specs
            )
    except Exception:  # pragma: no cover - never break imports
        pass

    orig = getattr(module, "build_help_text", None)
    if callable(orig):

        def build_help_text(*args, **kwargs):
            text = orig(*args, **kwargs).replace(_HEADER_FROM, _HEADER_TO, 1)
            for src, dst in _TEXT_REPLACEMENTS:
                text = text.replace(src, dst)
            return text

        module.build_help_text = build_help_text


if "nanobot.command.builtin" not in sys.modules:
    import importlib.abc

    class _ZhLoader(importlib.abc.Loader):
        def __init__(self, orig):
            self._orig = orig

        def create_module(self, spec):
            return self._orig.create_module(spec)

        def exec_module(self, module):
            self._orig.exec_module(module)
            _apply(module)

    class _ZhFinder(importlib.abc.MetaPathFinder):
        _active = False

        def find_spec(self, fullname, path, target=None):
            if fullname != "nanobot.command.builtin" or _ZhFinder._active:
                return None
            _ZhFinder._active = True
            try:
                spec = importlib.machinery.PathFinder.find_spec(fullname, path, target)
            finally:
                _ZhFinder._active = False
            if spec is None or spec.loader is None:
                return spec
            spec.loader = _ZhLoader(spec.loader)
            return spec

    sys.meta_path.insert(0, _ZhFinder())
