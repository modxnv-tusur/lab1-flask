gunicorn --bind 127.0.0.1:5000 --timeout 120 wsgi:app & APP_PID=$!
sleep 30
echo start client
python3 client.py
sleep 5
echo $APP_PID
kill -TERM $APP_PID
exit 0
