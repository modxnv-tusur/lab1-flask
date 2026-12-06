import random

# Библиотека Keras для нейронной сети
import keras

# Входной слой сети и модель сети
from keras.layers import Input
from keras.models import Model

# Функции обработки результатов нейронной сети
from keras.applications.resnet50 import preprocess_input, decode_predictions

import os

# Модуль работы с изображениями
from PIL import Image
import numpy as np

height = 224
width = 224

nh = 224
nw = 224
ncol = 3

# Загружаем стандартную предобученную нейронную сеть
visible2 = Input(shape=(nh, nw, ncol), name='imginp')

resnet = keras.applications.resnet_v2.ResNet50V2(
    include_top=True,
    weights='imagenet',
    input_tensor=visible2,
    input_shape=None,
    pooling=None,
    classes=1000
)


# Чтение изображений из каталога
def read_image_files(files_max_count, dir_name):

    # Получаем только файлы, исключая каталоги
    files = [
        item.name for item in os.scandir(dir_name)
        if item.is_file()
    ]

    files_count = files_max_count

    if files_max_count > len(files):
        files_count = len(files)

    image_box = [[]] * files_count

    # Читаем изображения в список
    for file_i in range(files_count):
        image_box[file_i] = Image.open(
            dir_name + '/' + files[file_i]
        )

    return files_count, image_box


# Возвращаем результаты работы нейронной сети
def getresult(image_box):
    files_count = len(image_box)
    images_resized = [[]] * files_count

    # Нормализуем изображения и преобразуем в NumPy
    for i in range(files_count):
        images_resized[i] = np.array(
            image_box[i].resize((height, width))
        ) / 255.0

    images_resized = np.array(images_resized)

    # Подаем изображения на вход нейронной сети
    out_net = resnet.predict(images_resized)

    # Получаем наиболее вероятный класс
    decode = decode_predictions(out_net, top=1)

    return decode


# Предварительный запуск сети
# fcount, fimage = read_image_files(1, './static')
# decode = getresult(fimage)
