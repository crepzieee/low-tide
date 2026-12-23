#!/bin/bash
# build.sh <electron win zip> <three+bvh lib dir> <out dir>: makes the Windows folder and its zip
set -e; here=$(cd "$(dirname "$0")" && pwd); out=$3/LowTide; rm -rf "$out"; mkdir -p "$out"; unzip -q "$1" -d "$out"; cd "$out"; find locales -type f ! -name en-US.pak -delete; rm -f resources/default_app.asar vk_swiftshader.dll.bak
mkdir -p resources/app/web; cp "$here"/{main.js,probe.js,package.json,icon.png} resources/app/; cp -r "$here"/../web/{index.html,js,a} resources/app/web/; mkdir resources/app/web/lib; cp "$2"/* resources/app/web/lib/
sed -i 's#https://cdn.jsdelivr.net/npm/three@[^"]*#./lib/three.module.js#;s#https://cdn.jsdelivr.net/npm/three-mesh-bvh@[^"]*#./lib/index.module.js#' resources/app/web/index.html
node "$here/exe.mjs" electron.exe "Low Tide.exe" "$here/icon.png"; rm electron.exe; cp "$here"/{README,CREDITS}.txt .; cd ..; rm -f LowTide.zip; zip -qr -9 LowTide.zip LowTide; ls -la LowTide.zip
