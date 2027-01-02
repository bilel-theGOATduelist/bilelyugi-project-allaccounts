import os,re,sys
N='GAME_Bilel-Yugi_v15_TEST'; root='/home/claude/rel15/'+N; SHA=sys.argv[1]; ART='BilelYugi-client-lead-v15'
BOT='bbe1965714a361a4820e5856f9c77a1f7d17dca3a78503ad99ed6f62caead1e3'
import hashlib
BOT13='a8240db34ac62e9d11589e276746b2484a3a75f8ccf8868cde9b0b797855007b'
BOT2=hashlib.sha256(open(root+'/files/WindBot/ExecutorBase.dll','rb').read()).hexdigest()
F=sorted(os.path.relpath(os.path.join(d,f),root+'/files').replace('/','\\') for d,_,fs in os.walk(root+'/files') for f in fs)
W=[f for f in F if f.startswith('WindBot')]; M=['EDOPro.exe']+[f for f in F if f not in W and f!='EDOPro.exe']
OLD=['puzzles\\BilelYugi_Test26_VexSet-Zones-Almost-Full.lua']
bar='echo ============================================================'
i=['@echo off','setlocal','title INSTALL '+N,'set "GAME=C:\\BilelYugi"','set "PKG=%s"'%N,'set "SRC=%~dp0files"',bar,'echo  INSTALL '+N,bar,'echo.','echo  Please wait, this takes a few seconds...','echo.','if not exist "%GAME%\\EDOPro.exe" goto NOGAME']
i+=['if not exist "%%SRC%%\\%s" goto NOSRC'%f for f in M[1:]+W]
i+=['if exist "%SRC%\\EDOPro.exe" goto CHECK','set "ZIP="',
 'for %%%%z in ("%%USERPROFILE%%\\Downloads\\%s*.zip" "%%~dp0%s*.zip") do if exist "%%%%~z" set "ZIP=%%%%~z"'%(ART,ART),
 'if not defined ZIP goto NOCLIENT','echo  Found the game file: %ZIP%','echo  Please wait, checking it...','set "TMPD=%TEMP%\\bilelyugi_v15_client"','if exist "%TMPD%" rmdir /s /q "%TMPD%"',
 'powershell -NoProfile -Command "Expand-Archive -LiteralPath $env:ZIP -DestinationPath $env:TMPD -Force"',
 'for /r "%TMPD%" %%f in (ygoprodll.exe) do if exist "%%f" copy /Y "%%f" "%SRC%\\EDOPro.exe" >nul','if exist "%TMPD%" rmdir /s /q "%TMPD%"','if not exist "%SRC%\\EDOPro.exe" goto NOCLIENT',
 ':CHECK','certutil -hashfile "%%SRC%%\\EDOPro.exe" SHA256 | findstr /i "%s" >nul'%SHA,'if errorlevel 1 goto BADCLIENT','echo  The game file is the right one.','echo.','echo  Make sure the game is CLOSED. Then press a key to install...','pause >nul','echo  Please wait...']
dirs=sorted({os.path.dirname(f).replace('/','\\') for f in [x.replace('\\','/') for x in M+W]}-{'' })
i+=['if not exist "%%GAME%%\\%s" mkdir "%%GAME%%\\%s"'%(d,d) for d in dirs if d!='WindBot']
for f in M: i+=['call :ONE "%s"'%f,'if errorlevel 1 goto FAIL']
for f in OLD: i+=['if exist "%%GAME%%\\%s" ren "%%GAME%%\\%s" "%s.BACKUP-%%PKG%%"'%(f,f,f.split('\\')[-1])]
i+=['echo  The word "Summa" in the game texts...','set "STR=%GAME%\\expansions\\strings.conf"','if not exist "%STR%" goto NEWSTR','findstr /c:"!system 1053 " "%STR%" >nul','if not errorlevel 1 goto STRDONE',
 'if not exist "%STR%.BACKUP-%PKG%" copy /Y "%STR%" "%STR%.BACKUP-%PKG%" >nul','echo.>>"%STR%"','echo !system 1053 Summa>>"%STR%"','goto STRDONE',
 ':NEWSTR','echo !system 1053 Summa>"%STR%"','echo new>"%STR%.NEW-%PKG%"',':STRDONE','findstr /c:"setname 0xb01 " "%STR%" >nul','if not errorlevel 1 goto FAMDONE',
 'if exist "%STR%.NEW-%PKG%" goto FAMADD','if not exist "%STR%.BACKUP-%PKG%" copy /Y "%STR%" "%STR%.BACKUP-%PKG%" >nul',':FAMADD','echo.>>"%STR%"','echo !setname 0xb01 Bridge>>"%STR%"','echo !setname 0xb02 Vex-Play>>"%STR%"','echo !setname 0xb03 Break>>"%STR%"','echo !setname 0xb04 Blind>>"%STR%"','echo !setname 0xb05 Reverse>>"%STR%"','echo !setname 0xb06 Extra Deck Spell/Trap>>"%STR%"','echo !setname 0xb07 Phase card>>"%STR%"','echo !setname 0xb08 Neutral>>"%STR%"','echo !setname 0xb09 Double-sided>>"%STR%"','echo !setname 0xb0a Vex Armament>>"%STR%"',':FAMDONE',
 'echo  The computer opponent...','set "BOT=%GAME%\\WindBot\\ExecutorBase.dll"','if not exist "%BOT%" goto NOBOT',
 'certutil -hashfile "%%BOT%%" SHA256 | findstr /i "%s" >nul'%BOT,'if not errorlevel 1 goto DOBOT','certutil -hashfile "%%BOT%%" SHA256 | findstr /i "%s" >nul'%BOT13,'if not errorlevel 1 goto DOBOT','certutil -hashfile "%%BOT%%" SHA256 | findstr /i "%s" >nul'%BOT2,'if errorlevel 1 goto NOBOT',':DOBOT']
for f in W: i+=['call :ONE "%s"'%f,'if errorlevel 1 goto FAIL']
i+=['goto DONE',':NOBOT','echo.','echo  WARNING: the computer opponent on this PC is another version. It was NOT changed.','echo  Everything else is installed. Send a photo of this window to the Lead.','echo.',
 ':DONE','echo.','echo  FINISHED. Bilel and Yugi v15 is installed.','echo  Next step: README_FIRST.txt, part TEST.','echo  To go back, run UNINSTALL_%PKG%.bat','echo.','pause','exit /b 0','',
 ':ONE','echo  Copying %~1','if not exist "%GAME%\\%~1" goto ISNEW','if exist "%GAME%\\%~1.NEW-%PKG%" goto DOCOPY','if exist "%GAME%\\%~1.BACKUP-%PKG%" goto DOCOPY','copy /Y "%GAME%\\%~1" "%GAME%\\%~1.BACKUP-%PKG%" >nul','if errorlevel 1 exit /b 1','goto DOCOPY',
 ':ISNEW','echo new>"%GAME%\\%~1.NEW-%PKG%"',':DOCOPY','copy /Y "%SRC%\\%~1" "%GAME%\\%~1" >nul','if errorlevel 1 exit /b 1','exit /b 0','',
 ':NOCLIENT','echo.','echo  STOP: the new game file was not found. Nothing was changed.','echo  Download %s.zip from GitHub (link in README_FIRST.txt)'%ART,'echo  and put it next to this INSTALL file. Do not rename it. Then run this file again.','pause','exit /b 1',
 ':BADCLIENT','del "%SRC%\\EDOPro.exe"','echo  STOP: this is not the v15 game file (old or damaged download). Nothing was changed.','echo  Delete the %s ZIP files, download it again, then run this file again.'%ART,'pause','exit /b 1',
 ':NOGAME','echo  STOP: %GAME%\\EDOPro.exe was not found. Nothing was changed.','pause','exit /b 1',':NOSRC','echo  STOP: files are missing. Extract the whole ZIP first. Nothing was changed.','pause','exit /b 1',':FAIL','echo  ERROR while copying. Is the game closed? Close it and run this file again.','pause','exit /b 1']
u=['@echo off','setlocal','title UNINSTALL '+N,'set "GAME=C:\\BilelYugi"','set "PKG=%s"'%N,bar,'echo  UNINSTALL '+N,bar,'echo.','echo  Make sure the game is CLOSED. Press a key to continue...','pause >nul','echo  Please wait...','set "BAD="']
u+=['call :ONE "%s"'%f for f in M+W+OLD+['expansions\\strings.conf']]
u+=['echo.','if defined BAD goto FAIL','echo  FINISHED. Your previous files are back.','pause','exit /b 0',':FAIL','echo  ERROR: some files were not restored. Close the game and run this file again.','pause','exit /b 1','',
 ':ONE','if exist "%GAME%\\%~1.BACKUP-%PKG%" goto REST','if exist "%GAME%\\%~1.NEW-%PKG%" goto DELNEW','exit /b 0',':REST','copy /Y "%GAME%\\%~1.BACKUP-%PKG%" "%GAME%\\%~1" >nul','if errorlevel 1 goto ONEBAD','del "%GAME%\\%~1.BACKUP-%PKG%"','exit /b 0',
 ':DELNEW','if exist "%GAME%\\%~1" del "%GAME%\\%~1"','if exist "%GAME%\\%~1" goto ONEBAD','del "%GAME%\\%~1.NEW-%PKG%"','exit /b 0',':ONEBAD','set "BAD=1"','exit /b 1']
for n,t in (('INSTALL_',i),('UNINSTALL_',u)):
    s='\r\n'.join(t)+'\r\n'; s.encode('ascii'); open(root+'/'+n+N+'.bat','w',newline='').write(s)
    L={x[1:].split()[0] for x in t if x.startswith(':')}; G=set(re.findall(r'(?:goto|call) :?([A-Z]+)\b',' \n'.join(t))); print(n,'labels missing:',G-L,'unused:',L-G)
print(len(M+W),'files',dirs)
