@echo off
rem Builds World Partition HLODs for PersistentLevel_WP. Close the Unreal editor first.
set UE="C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
set PROJ="%~dp0TheWhisperingBell.uproject"
%UE% %PROJ% /Game/Levels/PersistentLevel_WP -run=WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder -AllowCommandletRendering -SCCProvider=None -log
echo.
echo Finished with exit code %ERRORLEVEL%. Check above for errors, then reopen the editor.
pause
