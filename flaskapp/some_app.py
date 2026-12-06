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
from wtforms import (
    StringField,
    SubmitField,
    TextAreaField,
    SelectField,
    IntegerField
)

from wtforms.fields import ColorField

# Модули валидации полей формы
from wtforms.validators import (
    DataRequired,
    NumberRange,
    Regexp
)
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


# Индивидуальное задание лабораторной работы № 1
# Вариант 10. Нанесение креста на изображение

class Variant10Form(FlaskForm):

    # Имя пользователя
    openid = StringField(
        'Имя пользователя',
        validators=[
            DataRequired(
                message='Введите имя пользователя'
            )
        ]
    )

    # Исходное изображение
    upload = FileField(
        'Исходное изображение',
        validators=[
            FileRequired(
                message='Выберите изображение'
            ),
            FileAllowed(
                ['jpg', 'jpeg', 'png'],
                'Допускаются только JPG и PNG'
            )
        ]
    )

    # Выбор ориентации креста
    orientation = SelectField(
        'Вид креста',
        choices=[
            ('vertical', 'Вертикальный'),
            ('horizontal', 'Горизонтальный')
        ],
        default='vertical',
        validators=[DataRequired()]
    )

    # Выбор цвета креста
    color = ColorField(
        'Цвет креста',
        default='#ff0000',
        validators=[
            DataRequired(),
            Regexp(
                r'^#[0-9a-fA-F]{6}$',
                message='Некорректный цвет RGB'
            )
        ]
    )

    # Толщина линий креста
    thickness = IntegerField(
        'Толщина линий, %',
        default=5,
        validators=[
            DataRequired(),
            NumberRange(
                min=1,
                max=20,
                message='Допустимое значение от 1 до 20'
            )
        ]
    )

    # Проверка пользователя
    recaptcha = RecaptchaField()

    # Кнопка отправки формы
    submit = SubmitField('Обработать изображение')



# Модуль обработки изображений индивидуального задания
from variant10 import (
    draw_cross,
    get_histogram,
    histogram_to_svg
)

from PIL import UnidentifiedImageError


# Преобразование изображения в строку Base64
def image_to_base64(image):
    """
    Преобразует изображение Pillow в Data URI
    для непосредственного отображения в HTML.
    """

    with BytesIO() as buffer:

        # Сохраняем изображение в оперативную память
        image.save(buffer, format='PNG')

        # Кодируем изображение в Base64
        encoded = base64.b64encode(
            buffer.getvalue()
        ).decode('utf-8')

    return 'data:image/png;base64,' + encoded


# Индивидуальное задание. Вариант 10
@app.route('/variant10', methods=['GET', 'POST'])
def variant10_page():

    # Создаем форму ввода параметров
    form = Variant10Form()

    # Инициализируем переменные результата
    original_image = None
    result_image = None
    histogram_original = None
    histogram_result = None
    error = None

    # Проверяем отправку и корректность формы
    if form.validate_on_submit():

        try:

            # Открываем загруженное изображение
            with Image.open(form.upload.data.stream) as img:

                # Проверяем формат содержимого файла
                if img.format not in ('JPEG', 'PNG'):
                    raise ValueError(
                        'Допускаются только JPG и PNG'
                    )

                # Ограничиваем количество пикселей
                if img.width * img.height > 20000000:
                    raise ValueError(
                        'Изображение превышает 20 мегапикселей'
                    )

                # Ограничиваем размеры изображения,
                # сохраняя исходные пропорции
                img.thumbnail((1024, 1024))

                # Преобразуем изображение в RGB
                original = img.convert('RGB')

            # Наносим крест согласно параметрам формы
            result = draw_cross(
                original,
                form.orientation.data,
                form.color.data,
                form.thickness.data
            )

            # Вычисляем распределение цветов
            hist_original = get_histogram(original)
            hist_result = get_histogram(result)

            # Определяем общий масштаб графиков
            max_value = max(
                max(channel)
                for hist in (hist_original, hist_result)
                for channel in hist.values()
            )

            # Формируем график исходного изображения
            histogram_original = histogram_to_svg(
                hist_original,
                'Исходное изображение',
                max_value
            )

            # Формируем график результата
            histogram_result = histogram_to_svg(
                hist_result,
                'Обработанное изображение',
                max_value
            )

            # Подготавливаем изображения для HTML
            original_image = image_to_base64(original)
            result_image = image_to_base64(result)

        except (
            UnidentifiedImageError,
            Image.DecompressionBombError,
            OSError,
            ValueError
        ) as exc:

            # Записываем информацию об ошибке в журнал
            app.logger.warning(
                'Variant 10 image processing error: %s',
                exc
            )

            error = (
                'Не удалось обработать изображение. '
                'Проверьте формат и размер файла.'
            )

    # Передаем форму и результаты в HTML-шаблон
    return render_template(
        'variant10.html',
        form=form,
        original_image=original_image,
        result_image=result_image,
        histogram_original=histogram_original,
        histogram_result=histogram_result,
        error=error
    )


if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000)
