@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting Eye Mouse Control...
echo Press 'q' to quit the application
echo Blink your left eye to click
echo.

python eye_mouse_control.py

pause