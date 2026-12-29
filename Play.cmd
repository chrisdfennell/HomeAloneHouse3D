@echo off
rem Starts the Christmas house. The first start after a fresh copy builds and imports, that takes a few minutes.
title Christmas House
pwsh -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\play.ps1"
if errorlevel 1 pause
