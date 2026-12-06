
import requests
import os
import sys
import base64

from io import BytesIO
from PIL import Image


# Адрес веб-сервера.
# По умолчанию используется локальный сервер.
BASE_URL = os.getenv(
    'BASE_URL',
    'http://localhost:5000'
).rstrip('/')

# Максимальное время ожидания ответа сервера
TIMEOUT = 180

# Размер входного изображения ResNet50V2
IMAGE_WIDTH = 224
IMAGE_HEIGHT = 224


try:

    print('Server:', BASE_URL)

    # Проверка главной страницы
    r = requests.get(
        BASE_URL + '/',
        timeout=TIMEOUT
    )

    print(r.status_code)
    r.raise_for_status()
    print(r.text)

    # Проверка страницы с шаблоном Jinja2
    r = requests.get(
        BASE_URL + '/data_to',
        timeout=TIMEOUT
    )

    print(r.status_code)
    r.raise_for_status()
    print(r.text)

    # Формируем путь к исходному изображению
    path = os.path.join(
        './static',
        'image0008.png'
    )

    print('Original size:', os.path.getsize(path), 'bytes')

    # Создаем буфер для изображения в оперативной памяти
    with BytesIO() as buffer:

        # Открываем и подготавливаем изображение
        with Image.open(path) as img:

            img = img.resize(
                (IMAGE_WIDTH, IMAGE_HEIGHT)
            ).convert('RGB')

            # Записываем изображение в буфер
            img.save(buffer, format='PNG')

        # Получаем содержимое буфера
        img_data = buffer.getvalue()

    print('Optimized size:', len(img_data), 'bytes')

    # Кодируем подготовленное изображение в Base64
    b64 = base64.b64encode(img_data).decode('utf-8')

    print('Base64 size:', len(b64), 'bytes')

    # Создаем JSON-словарь
    jsondata = {
        'imagebin': b64
    }

    # Отправляем POST-запрос на сервер
    res = requests.post(
        BASE_URL + '/apinet',
        json=jsondata,
        timeout=TIMEOUT
    )

    print(res.status_code)

    # Проверяем успешность HTTP-запроса
    res.raise_for_status()

    # Получаем результат классификации
    result = res.json()

    # Проверяем наличие результата
    if not isinstance(result, dict) or not result:
        raise ValueError(
            'Invalid classification result'
        )

    print(result)

    # Проверка преобразования XML в HTML
    r = requests.get(
        BASE_URL + '/apixml',
        timeout=TIMEOUT
    )

    print(r.status_code)
    r.raise_for_status()
    print(r.text)

    # Все проверки выполнены успешно
    print('All tests passed successfully')

except (requests.RequestException, OSError, ValueError) as error:

    # Выводим сообщение об ошибке
    print('Error:', error, file=sys.stderr)

    # Возвращаем ненулевой код завершения
    sys.exit(1)


# Успешное завершение программы
sys.exit(0)
