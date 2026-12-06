import os
print("Hello world")

from flask import Flask
from flask import render_template

app = Flask(__name__)

# Ограничиваем размер входящего HTTP-запроса до 16 МБ
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Декоратор для вывода страницы по умолчанию
@app.route("/")
def hello():
    return " <html><head></head> <body> Hello World! </body></html>"


# Наша новая функция сайта
@app.route("/data_to")
def data_to():
    # Создаем переменные с данными для передачи в шаблон
    some_pars = {'user': 'Igor Popov', 'color': 'red'}
    some_str = 'Hello my dear friends!'
    some_value = 10

    # Передаем данные в шаблон и вызываем его
    return render_template(
        'simple.html',
        some_str=some_str,
        some_value=some_value,
        some_pars=some_pars
    )

# Модули работы с формами и полями в формах
from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, SubmitField, TextAreaField

# Модули валидации полей формы
from wtforms.validators import DataRequired
from flask_wtf.file import FileField, FileAllowed, FileRequired

# Секретный ключ приложения для CSRF-защиты
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')


# Настройки Google reCAPTCHA
app.config['RECAPTCHA_USE_SSL'] = True
app.config['RECAPTCHA_PUBLIC_KEY'] = os.getenv('RECAPTCHA_PUBLIC_KEY')
app.config['RECAPTCHA_PRIVATE_KEY'] = os.getenv('RECAPTCHA_PRIVATE_KEY')
app.config['RECAPTCHA_OPTIONS'] = {'theme': 'white'}


# Подключение Bootstrap
from flask_bootstrap import Bootstrap
bootstrap = Bootstrap(app)


# Создаем форму для загрузки файла
class NetForm(FlaskForm):

    # Поле для введения строки
    openid = StringField(
        'openid',
        validators=[DataRequired()]
    )

    # Поле загрузки файла
    upload = FileField('Load image', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'png', 'jpeg'], 'Images only!')
    ])

    # Поле формы с капчей
    recaptcha = RecaptchaField()

    # Кнопка отправки формы
    submit = SubmitField('send')

# Модуль проверки и преобразования имени файла
from werkzeug.utils import secure_filename
import os

# Подключаем модуль нейронной сети
import net as neuronet

# Метод обработки запросов GET и POST от клиента
@app.route("/net", methods=['GET', 'POST'])
def net():

    # Создаем объект формы
    form = NetForm()

    # Обнуляем переменные, передаваемые в форму
    filename = None
    neurodic = {}

    # Проверяем отправку формы и введенные данные
    if form.validate_on_submit():

        # Формируем безопасное имя файла
        filename = os.path.join(
            './static',
            secure_filename(form.upload.data.filename)
        )

        # Читаем только загруженное изображение
        with Image.open(form.upload.data.stream) as img:

            # Уменьшаем изображение до входного размера сети
            image = img.resize((224, 224)).convert('RGB')

        # Передаем одно изображение на классификацию
        decode = neuronet.getresult([image])

        # Записываем результаты классификации в словарь
        for elem in decode:
            neurodic[elem[0][1]] = elem[0][2]

        # Сохраняем уменьшенное изображение
        image.save(filename)

    # Передаем данные в HTML-шаблон
    return render_template(
        'net.html',
        form=form,
        image_name=filename,
        neurodic=neurodic
    )

from flask import request
from flask import Response

import base64
from PIL import Image
from io import BytesIO
import json


# Метод для обработки запроса от пользователя
@app.route("/apinet", methods=['GET', 'POST'])
def apinet():
    neurodic = {}

    # Проверяем, что в запросе JSON-данные
    if request.mimetype == 'application/json':

        # Получаем JSON-данные
        data = request.get_json()

        # Получаем изображение, закодированное в Base64
        filebytes = data['imagebin'].encode('utf-8')

        # Декодируем Base64 в исходные байты изображения
        cfile = base64.b64decode(filebytes)

        # Читаем изображение из оперативной памяти
        img = Image.open(BytesIO(cfile))

        # Классифицируем изображение
        decode = neuronet.getresult([img])

        neurodic = {}

        # Формируем словарь результатов
        for elem in decode:
            neurodic[elem[0][1]] = str(elem[0][2])
            print(elem)

        # Пример сохранения переданного файла
        # handle = open('./static/f.png', 'wb')
        # handle.write(cfile)
        # handle.close()

    # Преобразуем словарь в JSON-строку
    ret = json.dumps(neurodic)

    # Формируем HTTP-ответ
    resp = Response(
        response=ret,
        status=200,
        mimetype="application/json"
    )

    return resp

import lxml.etree as ET


@app.route("/apixml", methods=['GET', 'POST'])
def apixml():
    # Парсим XML-файл в DOM
    dom = ET.parse("./static/xml/file.xml")

    # Парсим шаблон в DOM
    xslt = ET.parse("./static/xml/file.xslt")

    # Получаем трансформер
    transform = ET.XSLT(xslt)

    # Преобразуем XML с помощью XSLT
    newhtml = transform(dom)

    # Преобразуем DOM в последовательность байтов
    strfile = ET.tostring(newhtml)

    return strfile

if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000)
