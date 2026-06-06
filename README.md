


1. Тут и месяца не хватит чтобы объяснить как все это запускать и возможные ошибки. Особенно на впс сервере. Но если интересно покапатся то вот список основных команд для сервера:

Подключение к серверу
ssh root@45.133.247.71

Перейти в папку проекта
cd /opt/worker

Проверка статуса git
git status

Обновить код из GitHub
git pull origin main

Проверить статус сервиса
systemctl status sales-worker.service

Перезапустить воркер
После обновления кода:
systemctl restart sales-worker.service

Остановить воркер
systemctl stop sales-worker.service

Запустить воркер
systemctl start sales-worker.service

Смотреть логи воркера LIVE
Самая полезная команда:
journalctl -u sales-worker.service -f
Выход:
Ctrl + C

Смотреть последние 100 строк логов
journalctl -u sales-worker.service -n 100

Смотреть логи за сегодня
journalctl -u sales-worker.service --since today

Проверить service-файл
systemctl cat sales-worker.service

Редактировать service-файл
nano /etc/systemd/system/sales-worker.service
После изменения обязательно:
systemctl daemon-reload
systemctl restart sales-worker.service

Проверить, жив ли процесс Python
ps aux | grep python

Смотреть файл логов
tail -f /opt/worker/worker.log

Проверить размер journal логов
journalctl --disk-usage

Очистить старые логи journal
Оставить только 7 дней:
journalctl --vacuum-time=7d

Полный цикл обновления воркера
Обычно тебе нужно только это:
ssh root@45.133.247.71
cd /opt/worker
git pull origin main
systemctl restart sales-worker.service
journalctl -u sales-worker.service -f

Полезно знать
Выйти из journalctl
Ctrl + C

Выйти из nano
Ctrl + X
Сохранить:
Y
Enter

Проверить путь Python
which python

Активировать venv вручную
source /opt/worker/venv/bin/activate

Запустить воркер вручную (для дебага)
cd /opt/worker
source venv/bin/activate
python main.py
Остановить:
Ctrl + C

Твой текущий production service
[Unit]
Description=Sales Analytics Worker
After=network.target postgresql.service

[Service]
User=root
WorkingDirectory=/opt/worker

Environment=PYTHONUNBUFFERED=1

ExecStart=/opt/worker/venv/bin/python -u /opt/worker/main.py

Restart=always
RestartSec=5

StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target

P.S.
Ну и тянуть надо не с моего репозитория изменения а с нового(github)