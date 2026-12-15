@echo off
cd /d %~dp0
powershell -NoProfile -Command "$py=(Get-Command pythonw -ErrorAction SilentlyContinue).Source; if(-not $py){$py=(Get-Command pyw).Source}; $s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Startup')+'\PuppyHabitPet.lnk'); $s.TargetPath=$py; $s.Arguments='\"%~dp0puppy_pet.py\"'; $s.WorkingDirectory='%~dp0'; $s.Description='Puppy Habit Pet - habit reminders'; $s.Save()"
echo.
echo Done bhai! Ab laptop on hote hi puppy khud aa jayega.
echo Hatana ho toh: Win+R dabao, shell:startup likho, PuppyHabitPet shortcut delete kar do.
pause
