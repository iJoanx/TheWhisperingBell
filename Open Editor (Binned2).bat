@echo off
rem Opens the editor with the Binned2 memory allocator instead of mimalloc (memory test).
start "" "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0TheWhisperingBell.uproject" -binnedmalloc2
