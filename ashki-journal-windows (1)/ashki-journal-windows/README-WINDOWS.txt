ASHKI JOURNAL FOR WINDOWS
=========================

What this is
  A small Windows program that opens Ashki Journal in its own window, like a normal app.
  It works offline. Your journal stays on your computer.

HOW TO MAKE THE .EXE (you only do this once)
  1. Unzip this folder first. Do not run things from inside the zip.
  2. Double-click  build_exe.bat
  3. Wait a minute or two. It needs internet once, to download PyInstaller.
  4. When it says Done, your app is:  dist\AshkiJournal.exe
  5. Double-click AshkiJournal.exe. You can move it anywhere, make a desktop shortcut
     (right-click > Send to > Desktop) or pin it to your taskbar.

TRY IT WITHOUT BUILDING (good for testing changes)
  Double-click  run_without_exe.bat
  It does the same thing using Python directly. Close its black window to stop it.

WHAT YOU SHOULD EXPECT
  - A window opens with the journal. It uses Chrome if you have it, otherwise Edge.
  - Closing the window stops the program.
  - Windows may say "Windows protected your PC" the first time, because the .exe is not
    signed. Click More info, then Run anyway. It is your own app.
  - Some antivirus programs dislike any program made with PyInstaller. If yours blocks it,
    use run_without_exe.bat, or add AshkiJournal.exe to the antivirus allowed list.

WHERE YOUR JOURNAL IS STORED
  Inside a private browser profile here:
     %LOCALAPPDATA%\AshkiJournal\profile
  (Paste that into the File Explorer address bar to open it.)
  Clearing it, or deleting that folder, erases your journal. So save a backup file often:
  Backup > Save backup file. Keep it somewhere safe such as Google Drive.

MOVING YOUR JOURNAL FROM YOUR PHONE OR THE WEB VERSION
  The Windows app is a separate copy and starts empty.
  On the old one: Backup > Save backup file.
  In the Windows app: Backup > Restore from file.

CHANGING THE APP
  When you get a new version of the app, replace  app\index.html  with the new
  index.html and run build_exe.bat again. Or just test it with run_without_exe.bat.

IF SOMETHING GOES WRONG
  - Nothing opens: run run_without_exe.bat and read the messages, then tell Claude.
  - "Ports are all in use": close other programs and try again. Journals are kept per
    port, so the app tries 8473 first. If it ever has to use another one, your journal
    will look empty. Close everything and start again so it uses 8473.
  - Voice-to-text does not work: it needs internet and the microphone. Allow the mic when
    asked. If you use Edge, also check Windows Settings > Privacy > Speech >
    Online speech recognition is On, or install Chrome and try again.
  - build_exe.bat fails: copy the red messages and send them to Claude.

TO REMOVE IT
  Delete AshkiJournal.exe and the folder %LOCALAPPDATA%\AshkiJournal
  (save a backup file first).

Made by Ashki Studio.
