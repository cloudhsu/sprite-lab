$ErrorActionPreference = 'Stop'
$computer = Get-CimInstance Win32_ComputerSystem
$processor = Get-CimInstance Win32_Processor | Select-Object -First 1 Name, NumberOfCores, NumberOfLogicalProcessors
$video = @(Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion)
[ordered]@{
    total_physical_memory_bytes = $computer.TotalPhysicalMemory
    processor = $processor
    video_controllers = $video
} | ConvertTo-Json -Depth 4 -Compress
