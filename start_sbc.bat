@echo off
echo Starting Sarvatobhadra Chakra Application...
echo.
echo The application will open in your browser at http://localhost:9000
echo.
echo Press Ctrl+C to stop the server when done.
echo.

cd /d "%~dp0"
python -m streamlit run app.py --server.port 9000 --server.headless true --server.address localhost

pause
