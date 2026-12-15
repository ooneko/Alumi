#!/bin/zsh
# 双击打开，保留上次保存的参数。可传入自定义 JSON 与目标目录。
set -eu
root="${0:A:h}"
export PATH="$PATH:$HOME/.local/share/fnm/aliases/default/bin:/opt/homebrew/bin:/usr/local/bin"
out="${2:-$root/../我的铝型材设计}"
input="${1:-$root/examples/bench.json}"
if [[ $# -eq 0 && -f "$out/design.json" ]]; then
    input="$out/design.json"
fi
echo "Alumi 正在用 Sculta 生成装配和图纸。关闭此窗口可停止本机调整服务。"
exec python3 -B "$root/scripts/frame.py" serve "$input" -o "$out" --open
