# Third-party skills (copied by hand, pinned, reviewed 2026-12-29)
All MIT-licensed; each folder keeps its upstream LICENSE. No install scripts were run (roblox-reels-skill's
install.sh pipes a remote script and was NOT executed). Only text/code files were copied (no binaries, no node_modules).

| Folder | Upstream | Pinned commit |
|---|---|---|
| roblox-reels, roblox-in-this-town, captions | github.com/playlikemen/roblox-reels-skill | fd5397d9f4dd28640caabd70c4ccf7bcf8c03047 |
| snx-style, snx-style-camera-movement, snx-style-3d-bugs-check | github.com/Stupi9/snx-style-skills | affe29e42654095e8f1b78f024f06ea5725be860 |
| roblox-style-video | github.com/yuzhang-zhong/roblox-style-video | ea488555371d3e83cf7d7d968636bf9240501921 |
| animate-roblox-characters | github.com/dillydog580/animate-roblox-characters | 9f73625a84abdf40144bf769d5c72f6d9a93318e |

Excluded on purpose:
- roblox-reels audio (numbers-bgm.mp3, in-this-town-huss.mp3, huss-huss-huss.mp3): no licence statement, so not cleared for commercial use.
- Sketchfab downloads: not used.
- SoftGB "Roblox Starter Rigs" v1.2 (owner's $0 checkout, 2026-12-30): `Starter_Blocky_Rig.blend` IS used as the R6 body (personal + commercial use allowed). Redistribution is prohibited, so it lives outside the repo (`SOFTGB_DIR`) and is never committed or uploaded. Its add-on was not run. Its "Roblox HD Faces" are not used (platform-owned face designs); our own decals are used instead. See horror3d/itt/softgb/README.md.
- animate-roblox-characters needs an interactive desktop Blender + MCP server: kept as reference only.
- roblox-reels / roblox-style-video catalog-search and Roblox Studio steps: not used (no game assets, no game branding).
