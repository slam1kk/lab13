# backup.ps1 — регламентный дамп БД проекта flask-mysql
$date = Get-Date -Format "yyyyMMdd_HHmm"
New-Item -ItemType Directory -Force -Path C:/education/mdk0602/lab13-backups | Out-Null
docker compose exec db sh -c "mysqldump --no-tablespaces -uapp -pstudent123 tasks > /tmp/dump.sql"
docker compose cp db:/tmp/dump.sql C:/education/mdk0602/lab13-backups/db_$date.sql
Write-Host "Копия сохранена: db_$date.sql"
