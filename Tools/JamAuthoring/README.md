# 可选蓝图制作工具

仅供主程生成新蓝图。运行时没有任何蓝图节点依赖这个模块；工具位于 `Tools`，项目不会自动加载它。队友直接使用已提交的 `.uasset` 即可。

需要 UE 5.8.4 和 VS 2022 C++ 工具链。在仓库根目录执行：

```powershell
& 'D:\UE\UE_5.8\Engine\Build\BatchFiles\RunUAT.bat' BuildPlugin "-Plugin=$PWD\Tools\JamAuthoring\JamAuthoring.uplugin" "-Package=$PWD\Artifacts\JamAuthoringTool" -TargetPlatforms=Win64
```

生成脚本需要用 `UnrealEditor-Cmd.exe` 打开工程，加上 `-PLUGIN=<编译产物中的 JamAuthoring.uplugin>`、`-EnablePlugins=JamAuthoring`、`-run=pythonscript` 和 `-script=<脚本绝对路径>`。首次顺序是 `BuildDayThreeContent.py`、`BuildDayThreeMap.py`、`BuildRuntimeSmokeTest.py`。

脚本只创建新资产；已有蓝图保留，已有试玩地图拒绝覆盖。不要为了重新运行脚本删除队友改过的资产。生成后的文件用正常蓝图编辑器继续维护，修改前按团队约定加锁。

常规验证使用 `Scripts/TestPrototype.ps1`，不需要编译或加载本工具。
