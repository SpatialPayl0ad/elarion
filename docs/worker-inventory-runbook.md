# Shared Windows worker inventory
Status: prepared, not executed. Run locally with owner present, when the computer is not being used. No administrator elevation, installation, network discovery, uploads or configuration changes. Inspect battery and AC adapter physically first; stop for swelling, damage or overheating. Do not run stress tests.

In Windows PowerShell:
```powershell
Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model,TotalPhysicalMemory
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber
Get-CimInstance Win32_PhysicalMemory | Select-Object Capacity,Speed,ConfiguredClockSpeed
Get-CimInstance Win32_PhysicalMemoryArray | Select-Object MemoryDevices,MaxCapacityEx
Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion
Get-PhysicalDisk | Select-Object MediaType,Size,HealthStatus,OperationalStatus
Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter,Size,SizeRemaining
Get-CimInstance Win32_Battery | Select-Object BatteryStatus,EstimatedChargeRemaining
Get-NetAdapter -Physical | Select-Object InterfaceDescription,Status,LinkSpeed
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
  nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version,temperature.gpu --format=csv
}
```
If a command is unavailable or denied, record unknown; do not elevate automatically. Do not collect usernames, serial numbers, MAC addresses, IPs, game lists or personal files. Review output before sharing; keep actual inventory private. Verify maximum RAM against exact manufacturer model documentation; CIM maximum is advisory. Battery status does not prove physical safety. Record whether idle windows and manual opt-in are acceptable. No persistent service or firewall change until separately authorized.

## Acceptance
Inventory is evidence only, not enrollment. Begin with CPU-only synthetic work; measure resource consumption before allowing GPU inference. Establish baseline gaming performance with owner consent; test cancellation and model unload separately. If interference or unsafe thermal behavior occurs, disable worker. Keep Windows, game installations and user profiles unchanged. No access to production credentials or protected datasets.
