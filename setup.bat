@echo off
echo Setting up Text-to-SQL Agent...

REM Activate virtual environment
call venv\Scripts\activate

REM Create database
echo Creating database...
mysql -u root -p < setup_database.sql

REM Start the application
echo Starting application...
python main.py

pause
