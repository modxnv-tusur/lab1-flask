
"""
Лабораторная работа № 1.
Индивидуальное задание. Вариант 10.

Нанесение вертикального или горизонтального
креста заданного цвета на изображение.
"""

from PIL import ImageDraw, ImageColor


def draw_cross(image, orientation, color, thickness=5):
    """
    Наносит крест на исходное изображение.

    image       - исходное изображение Pillow;
    orientation - vertical или horizontal;
    color       - цвет в формате #RRGGBB;
    thickness   - толщина линий в процентах.

    Возвращает новое изображение.
    """

    # Проверяем входные параметры
    if orientation not in ('vertical', 'horizontal'):
        raise ValueError('Недопустимый вид креста')

    if not 1 <= thickness <= 20:
        raise ValueError('Недопустимая толщина линий')

    # Преобразуем цвет в формат RGB
    rgb = ImageColor.getrgb(color)

    # Создаем копию, сохраняя исходное изображение
    result = image.convert('RGB')

    # Получаем размеры изображения
    width, height = result.size

    # Определяем координаты центра
    cx = width // 2
    cy = height // 2

    # Рассчитываем толщину линий в пикселях
    line_width = max(
        1,
        round(min(width, height) * thickness / 100)
    )

    # Определяем длины линий креста
    if orientation == 'vertical':

        dx = round(width * 0.2)
        dy = round(height * 0.4)

    else:

        dx = round(width * 0.4)
        dy = round(height * 0.2)

    # Создаем объект рисования
    draw = ImageDraw.Draw(result)

    # Рисуем горизонтальную линию
    draw.line(
        [(cx - dx, cy), (cx + dx, cy)],
        fill=rgb,
        width=line_width
    )

    # Рисуем вертикальную линию
    draw.line(
        [(cx, cy - dy), (cx, cy + dy)],
        fill=rgb,
        width=line_width
    )

    return result


def get_histogram(image):
    """
    Возвращает распределение интенсивности
    пикселей по трем цветовым каналам RGB.

    Каждый канал содержит 256 значений.
    """

    # Получаем гистограмму RGB
    histogram = image.convert('RGB').histogram()

    # Разделяем данные по цветовым каналам
    return {
        'red': histogram[0:256],
        'green': histogram[256:512],
        'blue': histogram[512:768]
    }



def histogram_to_svg(histogram, title='RGB histogram',
                     max_value=None):
    """
    Формирует SVG-график распределения цветов RGB
    с логарифмическим масштабом вертикальной оси.
    """

    import math
    from html import escape

    # Размеры графика
    width = 640
    height = 360

    # Отступы
    left = 80
    right = 25
    top = 55
    bottom = 60

    plot_width = width - left - right
    plot_height = height - top - bottom

    # Максимальное количество пикселей
    if max_value is None:
        max_value = max(
            max(histogram['red']),
            max(histogram['green']),
            max(histogram['blue']),
            1
        )

    max_value = max(max_value, 1)

    # Округляем верхнюю границу до степени десяти
    max_power = max(
        1,
        math.ceil(math.log10(max_value))
    )

    axis_max = 10 ** max_power

    log_max = math.log10(1 + axis_max)

    # Преобразование количества пикселей
    # в вертикальную координату графика
    def get_y(count):
        return (
            top + plot_height
            - math.log10(1 + count)
            / log_max * plot_height
        )

    # Начало SVG-документа
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}">',

        f'<rect width="{width}" height="{height}" '
        'fill="white"/>',

        f'<text x="{width / 2}" y="22" '
        'font-family="Arial" font-size="16" '
        'text-anchor="middle">'
        f'{escape(title)}</text>',

        f'<text x="{width / 2}" y="42" '
        'font-family="Arial" font-size="11" '
        'fill="#666666" text-anchor="middle">'
        'Логарифмический масштаб</text>'
    ]

    # Значения логарифмической шкалы
    ticks = [0] + [
        10 ** i for i in range(max_power + 1)
    ]

    # Горизонтальная координатная сетка
    for value in ticks:

        y = get_y(value)

        svg.append(
            f'<line x1="{left}" y1="{y}" '
            f'x2="{left + plot_width}" y2="{y}" '
            'stroke="#dddddd"/>'
        )

        svg.append(
            f'<text x="{left - 8}" y="{y + 4}" '
            'font-family="Arial" font-size="10" '
            'text-anchor="end">'
            f'{value}</text>'
        )

    # Вертикальная координатная сетка
    for value in (0, 64, 128, 192, 255):

        x = left + value / 255 * plot_width

        svg.append(
            f'<line x1="{x}" y1="{top}" '
            f'x2="{x}" y2="{top + plot_height}" '
            'stroke="#eeeeee"/>'
        )

        svg.append(
            f'<text x="{x}" '
            f'y="{top + plot_height + 18}" '
            'font-family="Arial" font-size="11" '
            'text-anchor="middle">'
            f'{value}</text>'
        )

    # Координатные оси
    svg.append(
        f'<path d="M {left} {top} '
        f'V {top + plot_height} '
        f'H {left + plot_width}" '
        'stroke="black" fill="none"/>'
    )

    # Цвета и стили линий
    channels = [
        ('red', '#FF0000', ''),
        ('green', '#008000', '6,3'),
        ('blue', '#0000FF', '2,2')
    ]

    # Построение распределения цветов
    for channel, color, dash in channels:

        points = []

        for intensity, count in enumerate(
            histogram[channel]
        ):

            x = left + intensity / 255 * plot_width
            y = get_y(count)

            points.append(f'{x:.2f},{y:.2f}')

        points_string = ' '.join(points)

        svg.append(
            f'<polyline points="{points_string}" '
            f'stroke="{color}" '
            'stroke-width="1.5" '
            f'stroke-dasharray="{dash}" '
            'stroke-opacity="0.85" '
            'fill="none"/>'
        )

    # Подпись горизонтальной оси
    svg.append(
        f'<text x="{left + plot_width / 2}" '
        f'y="{height - 14}" '
        'font-family="Arial" font-size="12" '
        'text-anchor="middle">'
        'Интенсивность цвета</text>'
    )

    # Подпись вертикальной оси
    svg.append(
        f'<text x="16" y="{top + plot_height / 2}" '
        f'transform="rotate(-90 16 '
        f'{top + plot_height / 2})" '
        'font-family="Arial" font-size="12" '
        'text-anchor="middle">'
        'Количество пикселей</text>'
    )

    # Завершение SVG-документа
    svg.append('</svg>')

    return '\n'.join(svg)
