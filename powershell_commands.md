## Power Shell Commands for scheduler automation

$action = New-ScheduledTaskAction -Execute "C:\Users\user2\AppData\Local\Programs\Python\Python313\python.exe" -Argument "task_handler.py" -WorkingDirectory "C:\Users\user2\Desktop\daily_vocabulary_service-main"; $trigger = New-ScheduledTaskTrigger -Daily -At 9:00AM; $principal = New-ScheduledTaskPrincipal -UserId "$env:USERNAME" -LogonType Interactive -RunLevel Highest; $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable; Register-ScheduledTask -TaskName "DailyVocabularyMailer" -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description "Sends daily vocabulary emails to subscribers";




schtasks /create /tn "VocabularyViewTrigger" /tr "\"C:\Users\user2\AppData\Local\Programs\Python\Python313\Scripts\streamlit.exe\" run trigger.py" /sc daily /st 14:30 /f /rl highest /sd %date% /ru %USERNAME% /rp "" /it

Key differences:

/tn - Task name
/tr - Task run (the command to execute)
/sc - Schedule type (daily)
/st - Start time (14:30)
/f - Force create (overwrites if exists)
/rl highest - Run with highest privileges
/it - Interactive mode (allows running with battery)
Note: This doesn't include the working directory setting. To add it, you'll need to create a wrapper batch file or use PowerShell's Register-ScheduledTask as you currently have.