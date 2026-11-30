@echo off
title Tailscale Setup
echo Starting Tailscale and connecting...
tailscale up
echo.
echo Install Tailscale on your other devices (laptop, phone) from https://tailscale.com/download
echo Sign in with the same account.
echo Then browse to:  http://%COMPUTERNAME%:3000
echo.
echo For HTTPS run:  tailscale serve --bg 3000
pause
