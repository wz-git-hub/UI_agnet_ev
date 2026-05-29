@echo off
title Multi-Agent Dashboard
cd /d "%~dp0"
echo Starting Multi-Agent Web UI on port 8508...
start http://127.0.0.1:8508
streamlit run app.py --server.port 8508 --server.headless true --server.address 127.0.0.1
