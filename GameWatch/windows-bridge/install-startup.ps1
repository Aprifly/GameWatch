$script = Join-Path $PSScriptRoot "start-bridge-hidden.vbs"
$action = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$script`""
$trigger = New-ScheduledTaskTrigger -AtLogOn
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Days 3650)
Register-ScheduledTask -TaskName "GameWatch Windows Bridge" -Action $action -Trigger $trigger -Settings $settings -Description "Starts the local GameWatch bridge after Windows logon." -Force
Write-Host "已创建登录启动任务：GameWatch Windows Bridge"
