@echo off
echo ========================================
echo Git Push to VehicleTelematrix
echo ========================================
echo.

REM Initialize git if not already initialized
if not exist ".git" (
    echo Initializing Git repository...
    git init
    echo.
)

REM Add all files
echo Adding files to Git...
git add .
echo.

REM Create .gitignore if it doesn't exist
if not exist ".gitignore" (
    echo Creating .gitignore...
    echo __pycache__/ > .gitignore
    echo *.pyc >> .gitignore
    echo .vscode/ >> .gitignore
    echo *.log >> .gitignore
    echo.
)

REM Commit changes
echo Committing changes...
git commit -m "Initial commit: Vehicle Telemetry Visualization System"
echo.

REM Add remote repository
echo Adding remote repository...
git remote remove origin 2>nul
git remote add origin https://github.com/udhaia80/VehicleTelematrix.git
echo.

REM Push to main branch
echo Pushing to GitHub...
git branch -M main
git push -u origin main --force
echo.

echo ========================================
echo Push complete!
echo ========================================
pause
