"""提交说明检查小工具（Git/GitHub 协作练习）。

为什么要检查提交说明（commit message，就是每次保存代码时写的那句话）：
- 过几个月回头看历史记录，能一眼看懂每次改了什么；
- 团队协作时，别人不用打开代码就知道这次改动的目的；
- 格式统一后，还能自动生成更新日志（changelog）。

这里学的是开源社区常用的 Conventional Commits 格式：
    类型(范围): 简短说明

例如：
    feat: 新增文件整理工具
    fix(csv): 跳过空行时不再报错
    docs: 更新自学日志

类型只能是下面几种：
    feat     新功能
    fix      修 bug
    docs     只改文档
    refactor 重构（不改功能，只整理代码）
    test     只改测试
    chore    杂务（改配置、升级依赖等）
    style    只改格式（空格、缩进）
    perf     性能优化

规则（故意保持简单，方便记住）：
1. 必须以「类型: 」或「类型(范围): 」开头，冒号后要有空格；
2. 说明不能为空，长度不超过 72 个字符；
3. 说明结尾不要加句号（。或 .）；
4. 如果有正文（第二行起），第一行和正文之间必须空一行。

用法：
    python3 commit_message_lint.py "feat: 新增文件整理工具"
    echo "fix: 修好空行报错" | python3 commit_message_lint.py -

退出码：0 = 合格，1 = 不合格（方便以后接进自动检查）。
"""

import re
import sys

ALLOWED_TYPES = {"feat", "fix", "docs", "refactor", "test", "chore", "style", "perf"}
MAX_SUBJECT_LENGTH = 72

# 类型(可选范围): 说明 —— 范围里不允许空格和括号
HEADER_RE = re.compile(
    r"^(?P<type>[a-z]+)(?:\((?P<scope>[^\s()]+)\))?(?P<bang>!)?: (?P<subject>.+)$"
)


def lint_message(message: str) -> list[str]:
    """检查一条提交说明，返回问题列表；空列表表示合格。"""
    problems: list[str] = []
    lines = message.strip("\n").splitlines()

    if not lines or not lines[0].strip():
        return ["提交说明不能为空"]

    header = lines[0].rstrip()
    match = HEADER_RE.match(header)
    if not match:
        problems.append(
            "第一行格式不对，应为「类型: 说明」或「类型(范围): 说明」，"
            "例如 feat: 新增文件整理工具"
        )
        return problems

    if match.group("type") not in ALLOWED_TYPES:
        problems.append(
            f"类型「{match.group('type')}」不在允许列表里："
            + "、".join(sorted(ALLOWED_TYPES))
        )

    subject = match.group("subject").strip()
    if not subject:
        problems.append("冒号后面的说明不能为空")
    if len(header) > MAX_SUBJECT_LENGTH:
        problems.append(
            f"第一行太长（{len(header)} 字符），请控制在 {MAX_SUBJECT_LENGTH} 字符以内"
        )
    if subject.endswith(("。", ".")):
        problems.append("说明结尾不要加句号")

    # 有正文时，第二行必须是空行
    if len(lines) > 1 and lines[1].strip():
        problems.append("第一行和正文之间要空一行")

    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("用法：")[1].strip())
        return 1
    message = sys.stdin.read() if argv[1] == "-" else argv[1]
    problems = lint_message(message)
    if problems:
        for problem in problems:
            print(f"✗ {problem}")
        return 1
    print("✓ 提交说明合格")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
