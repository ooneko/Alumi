本目录为离线预览模板。生成 HTML 时将样式、应用、Sculta GLB、配置和依赖一起嵌入，浏览器需支持 WebGL 2。打开本机服务的根页可重新生成，直接打开文件时仍可下载调整后的 JSON。

`three.min.js` 包含 Three.js 0.180.0、GLTFLoader 和 OrbitControls，按 MIT 许可分发，见 `LICENSE-three.txt`。构建时采用 esbuild 0.25.10，日常使用无需安装。更新时将 `deps.js` 复制到空的临时目录，执行以下命令，再将生成文件和上游许可复制回本目录。

```sh
npm init -y
npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.10
./node_modules/.bin/esbuild deps.js --bundle --global-name=T --target=es2020 --minify --format=iife --outfile=three.min.js
cp node_modules/three/LICENSE LICENSE-three.txt
```
