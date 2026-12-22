@echo off
setlocal EnableExtensions

title AI Revenue Agent - Project Setup

echo.
echo ========================================================
echo             AI REVENUE AGENT - SETUP
echo ========================================================
echo.

REM ========================================================
REM 1. SET PROJECT LOCATION
REM ========================================================

set "BASE=D:\AIWork"
set "PROJECT=%BASE%\ai-revenue-agent"

echo Project location:
echo %PROJECT%
echo.

REM Create base directory if it does not exist
if not exist "%BASE%" (
    echo Creating %BASE% ...
    mkdir "%BASE%"
)

if not exist "%PROJECT%" (
    echo Creating project directory...
    mkdir "%PROJECT%"
)

cd /d "%PROJECT%"

if errorlevel 1 (
    echo.
    echo ERROR: Could not access:
    echo %PROJECT%
    echo.
    pause
    exit /b 1
)

REM ========================================================
REM 2. CREATE DIRECTORIES
REM ========================================================

echo.
echo Creating directories...
echo.

for %%D in (
    "backend"
    "backend\app"
    "backend\app\api"
    "backend\app\agents"
    "backend\app\models"
    "backend\app\schemas"
    "backend\app\services"
    "backend\app\database"
    "backend\app\config"
    "backend\tests"
    "frontend"
    "frontend\app"
    "frontend\components"
    "frontend\lib"
    "frontend\public"
    "data"
    "docs"
    "scripts"
) do (
    if not exist "%PROJECT%\%%~D" (
        mkdir "%PROJECT%\%%~D"
        if errorlevel 1 echo ERROR creating %%~D
    )
)

REM ========================================================
REM 3. CREATE PYTHON PACKAGE FILES
REM ========================================================

echo.
echo Creating Python package files...
echo.

for %%F in (
    "backend\app\__init__.py"
    "backend\app\api\__init__.py"
    "backend\app\agents\__init__.py"
    "backend\app\models\__init__.py"
    "backend\app\schemas\__init__.py"
    "backend\app\services\__init__.py"
    "backend\app\database\__init__.py"
    "backend\app\config\__init__.py"
    "backend\tests\__init__.py"
) do (
    if not exist "%PROJECT%\%%~F" (
        type nul > "%PROJECT%\%%~F"
    )
)

REM ========================================================
REM 4. CREATE BACKEND FILES
REM ========================================================

echo Creating backend files...

for %%F in (
    "backend\app\main.py"
    "backend\app\config\settings.py"
    "backend\app\database\connection.py"
    "backend\app\agents\lead_qualification_agent.py"
    "backend\app\agents\lead_scoring_agent.py"
    "backend\app\agents\sales_agent.py"
    "backend\app\agents\followup_agent.py"
    "backend\app\agents\analytics_agent.py"
    "backend\app\models\company.py"
    "backend\app\models\lead.py"
    "backend\app\models\conversation.py"
    "backend\app\models\activity.py"
    "backend\app\models\campaign.py"
    "backend\app\schemas\company.py"
    "backend\app\schemas\lead.py"
    "backend\app\schemas\conversation.py"
    "backend\app\schemas\campaign.py"
    "backend\app\api\leads.py"
    "backend\app\api\companies.py"
    "backend\app\api\campaigns.py"
    "backend\app\api\analytics.py"
    "backend\app\services\lead_service.py"
    "backend\app\services\scoring_service.py"
    "backend\app\services\rag_service.py"
    "backend\app\services\csv_service.py"
    "backend\requirements.txt"
    "backend\.env.example"
) do (
    if not exist "%PROJECT%\%%~F" (
        type nul > "%PROJECT%\%%~F"
    )
)

REM ========================================================
REM 5. CREATE TEST FILES
REM ========================================================

echo Creating test files...

for %%F in (
    "backend\tests\test_health.py"
    "backend\tests\test_leads.py"
    "backend\tests\test_scoring.py"
) do (
    if not exist "%PROJECT%\%%~F" (
        type nul > "%PROJECT%\%%~F"
    )
)

REM ========================================================
REM 6. CREATE FRONTEND PLACEHOLDERS
REM ========================================================

echo Creating frontend files...

for %%F in (
    "frontend\README.md"
) do (
    if not exist "%PROJECT%\%%~F" (
        type nul > "%PROJECT%\%%~F"
    )
)

REM ========================================================
REM 7. CREATE DATA / DOCUMENTATION FILES
REM ========================================================

echo Creating data and documentation files...

for %%F in (
    "data\sample_leads.csv"
    "docs\architecture.md"
    "docs\api.md"
    "docs\development.md"
) do (
    if not exist "%PROJECT%\%%~F" (
        type nul > "%PROJECT%\%%~F"
    )
)

REM ========================================================
REM 8. CREATE ROOT FILES
REM ========================================================

echo Creating root configuration files...

for %%F in (
    "Dockerfile"
    "docker-compose.yml"
    ".env.example"
    ".gitignore"
    "README.md"
) do (
    if not exist "%PROJECT%\%%~F" (
        type nul > "%PROJECT%\%%~F"
    )
)

REM ========================================================
REM 9. CREATE INITIAL .GITIGNORE
REM ========================================================

echo.
echo Writing .gitignore...

(
echo # Python
echo __pycache__/
echo *.py[cod]
echo *.pyo
echo.
echo # Virtual environments
echo venv/
echo .venv/
echo env/
echo.
echo # Environment variables
echo .env
echo.
echo # IDE
echo .vscode/
echo .idea/
echo.
echo # Node
echo node_modules/
echo .next/
echo.
echo # OS
echo Thumbs.db
echo Desktop.ini
echo.
echo # Logs
echo *.log
) > "%PROJECT%\.gitignore"

REM ========================================================
REM 10. CREATE SAMPLE CSV HEADER
REM ========================================================

echo.
echo Creating sample lead CSV...

(
echo name,phone,email,source,campaign,budget,location,requirement,timeline
) > "%PROJECT%\data\sample_leads.csv"

REM ========================================================
REM 11. SHOW RESULT
REM ========================================================

echo.
echo ========================================================
echo                 SETUP COMPLETE
echo ========================================================
echo.
echo Project created at:
echo %PROJECT%
echo.
echo Folder structure:
echo.

tree "%PROJECT%" /F

echo.
echo ========================================================
echo IMPORTANT
echo ========================================================
echo.
echo Git has NOT been initialized.
echo No packages have been installed.
echo No files have been committed.
echo.
echo Next step:
echo We will populate the FastAPI backend and PostgreSQL
echo configuration together.
echo.
echo ========================================================
echo.

pause
endlocal
