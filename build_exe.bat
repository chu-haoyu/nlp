@echo off
setlocal
cd /d %~dp0
set PY=python
py -3.14 --version >nul 2>nul && set PY=py -3.14
%PY% -m pip install -r requirements.txt
%PY% main.py train --corpus data\corpus.txt --model-dir model --user-dict data\user_dict.txt
%PY% -m PyInstaller -F -n pinyin_hanzi_converter main.py --add-data "data;data" --add-data "model;model"
echo.
echo Build finished. Executable path: dist\pinyin_hanzi_converter.exe
pause
