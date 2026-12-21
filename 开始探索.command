#!/bin/zsh
set -eu
cd -- "${0:A:h}"
godot="${GODOT_BIN:-/Applications/Godot.app/Contents/MacOS/Godot}"
if [[ ! -x "$godot" ]]; then
    print -u2 "未找到 Godot 4.6。请放入「应用程序」文件夹，或用 GODOT_BIN 指定引擎路径。"
    exit 1
fi

print "《南华里七号》完整三章版  ·  检查场景与资源"
for file in MainMenu Chapter01 Chapter02 Chapter03; do
    if [[ ! -f "$PWD/game/scenes/$file.tscn" ]]; then
        print -u2 "缺少 $file.tscn，请保留完整的 game 文件夹。"
        exit 1
    fi
done
"$godot" --headless --path "$PWD/game" --import
exec "$godot" --path "$PWD/game" "$@"
