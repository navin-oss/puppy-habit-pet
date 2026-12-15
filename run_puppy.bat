@echo off
cd /d %~dp0
rem Purana puppy chal raha ho toh pehle band karo, warna naya version
rem chalega hi nahi aur purana hi dikhta rahega
taskkill /IM pythonw.exe /F >nul 2>&1
timeout /t 1 /nobreak >nul
where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw puppy_pet.py
) else (
    start "" pyw puppy_pet.py
)
