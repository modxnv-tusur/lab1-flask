import requests
import os
from io import BytesIO
import base64

# Проверка главной страницы
r = requests.get('http://localhost:5000/')
print(r.status_code)
print(r.text)

# Проверка страницы с шаблоном Jinja2
r = requests.get('http://localhost:5000/data_to')
print(r.status_code)
print(r.text)

# Подготовка изображения
img_data = None

# Формируем путь к файлу
path = os.path.join('./static', 'image0008.png')

# Читаем файл и кодируем его в Base64
with open(path, 'rb') as fh:
    img_data = fh.read()
    b64 = base64.b64encode(img_data)

# Создаем JSON-словарь
jsondata = {'imagebin': b64.decode('utf-8')}

# Отправляем POST-запрос на сервер
res = requests.post(
    'http://localhost:5000/apinet',
    json=jsondata
)

# Выводим результат классификации
if res.ok:
    print(res.json())

# Проверка преобразования XML в HTML
try:
    r = requests.get('http://localhost:5000/apixml')
    print(r.status_code)

    if r.status_code != 200:
        exit(1)

    print(r.text)
except:
    exit(1)
