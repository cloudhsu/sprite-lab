$ErrorActionPreference = 'Stop'
Get-CimInstance Win32_VideoController |
    Select-Object Name, AdapterRAM, DriverVersion |
    ConvertTo-Json -Compress
