$ErrorActionPreference = "Stop"

Write-Host "Starting FastAPI backend on http://127.0.0.1:8000"
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoExit", "-Command", "cd '$PWD'; uvicorn app.main:app --reload"

Start-Sleep -Seconds 2

Write-Host "Starting Streamlit frontend on http://localhost:8501"
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoExit", "-Command", "cd '$PWD'; streamlit run frontend/streamlit_app.py"

Write-Host "Open http://localhost:8501 for the app UI."
