. D:\LabMind\environment.ps1
$p=Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList @('--headless=new','--disable-gpu','--remote-debugging-port=9224','--remote-debugging-address=127.0.0.1','--remote-allow-origins=http://localhost:9224','--user-data-dir=D:\LabMind\Cache\browser','--disk-cache-dir=D:\LabMind\Cache\browser-disk','--no-first-run','--disable-extensions','about:blank') -WindowStyle Hidden -PassThru -Wait
exit $p.ExitCode
