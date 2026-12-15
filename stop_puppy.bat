@echo off
title Puppy ko band karo
echo Puppy ko band kar raha hoon...
taskkill /IM pythonw.exe /F >nul 2>&1
if %errorlevel%==0 (
    echo Ho gaya bhai, puppy band ho gaya. Ab folder delete kar sakte ho.
) else (
    echo Puppy chal hi nahi raha tha, ya pehle se band hai.
)
pause
