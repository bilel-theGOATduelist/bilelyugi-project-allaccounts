import os,sys
src=open('/tmp/mkbat.py').read().replace("N='GAME_Vex-Windows_v9_TEST'","N='GAME_Vex-Windows_v10_TEST'")
root=N='GAME_Vex-Windows_v10_TEST'
F=[]
for d,_,fs in os.walk(root+'/files'):
    for f in fs: F.append(os.path.relpath(os.path.join(d,f),root+'/files').replace('/','\\'))
F.sort()
g={}
body=src[src.index('i=['):src.index("for n,t in (")]
g.update(N=N,F=['EDOPro.exe']+F); exec(body,g); i,u=g['i'],g['u']
# the client comes from the GitHub download
i.remove('if not exist "%SRC%\\EDOPro.exe" goto NOSRC'); i.remove('if not exist "%SRC%\\vex_strings_to_add.txt" goto NOSRC')
SHA='fa7a068d9a9a1ddfb5115deea22ab50ee4d53dfbd140fdfa3b8d78b102230d10'
k=i.index('echo  Make sure the game is CLOSED. Press a key to continue...')
i[k:k]=['if exist "%SRC%\\EDOPro.exe" goto CHECK','set "ZIP="',
 'for %%z in ("%USERPROFILE%\\Downloads\\BilelYugi-client-lead-v10*.zip" "%~dp0BilelYugi-client-lead-v10*.zip") do if exist "%%~z" set "ZIP=%%~z"',
 'if not defined ZIP goto NOCLIENT','echo  Found the game file: %ZIP%','set "TMPD=%TEMP%\\bilelyugi_v10_client"','if exist "%TMPD%" rmdir /s /q "%TMPD%"',
 'powershell -NoProfile -Command "Expand-Archive -LiteralPath $env:ZIP -DestinationPath $env:TMPD -Force"',
 'for /r "%TMPD%" %%f in (ygoprodll.exe) do if exist "%%f" copy /Y "%%f" "%SRC%\\EDOPro.exe" >nul','if exist "%TMPD%" rmdir /s /q "%TMPD%"','if not exist "%SRC%\\EDOPro.exe" goto NOCLIENT',
 ':CHECK','certutil -hashfile "%%SRC%%\\EDOPro.exe" SHA256 | findstr /i "%s" >nul'%SHA,'if errorlevel 1 goto BADCLIENT','echo  The game file is the right one.']
k=i.index('if not exist "%GAME%\\puzzles" mkdir "%GAME%\\puzzles"'); i.insert(k,'if not exist "%GAME%\\expansions\\pics" mkdir "%GAME%\\expansions\\pics"')
a,b=i.index('echo  Window title "Card window"...'),i.index(':STRDONE'); del i[a:b+1]
k=[x for x,l in enumerate(i) if l.startswith('echo  FINISHED')][0]
i[k:k+3]=['echo  FINISHED. New colored windows, 7 Vex Leaders and puzzles Test24 to Test31 are installed.']
k=i.index(':NOGAME')
i[k:k]=[':NOCLIENT','echo.','echo  STOP: the new game file was not found. Nothing was changed.','echo  Download BilelYugi-client-lead-v10.zip from GitHub (link in README_FIRST.txt)','echo  and put it next to this INSTALL file. Do not rename it. Then run this file again.','pause','exit /b 1',
 ':BADCLIENT','del "%SRC%\\EDOPro.exe"','echo  STOP: this is not the v10 game file (old or damaged download). Nothing was changed.','echo  Delete the old BilelYugi-client-lead-v10 ZIP files, download it again, then run this file again.','pause','exit /b 1']
u.remove('call :ONE "expansions\\strings.conf"')
for n,t in (('INSTALL_',i),('UNINSTALL_',u)):
    s='\r\n'.join(t)+'\r\n'; s.encode('ascii'); open(root+'/'+n+N+'.bat','w',newline='').write(s)
import re
for t in (i,u):
    L={x[1:].split()[0] for x in t if x.startswith(':')}; G=set(re.findall(r'(?:goto|call) :?([A-Z]+)',' \n'.join(t))); print('labels missing:',G-L,'unused:',L-G)
print(len(F)+1,'files')
