
import os

from PIL import Image

height = 224
width = 224

nh = 224
nw = 224
ncol = 3

# Нейронная сеть первоначально не загружена
resnet = None


# Отложенная загрузка нейронной сети
def load_model():
    global resnet

    if resnet is None:

        import keras
        from keras.layers import Input

        print("Loading ResNet50V2...", flush=True)

        visible2 = Input(
            shape=(nh, nw, ncol),
            name='imginp'
        )

        resnet = keras.applications.resnet_v2.ResNet50V2(
            include_top=True,
            weights='imagenet',
            input_tensor=visible2,
            input_shape=None,
            pooling=None,
            classes=1000
        )

        print("ResNet50V2 loaded successfully", flush=True)

    return resnet


# Чтение изображений из каталога
def read_image_files(files_max_count, dir_name):

    # Получаем только файлы изображений
    files = [
        item.name for item in os.scandir(dir_name)
        if item.is_file()
        and item.name.lower().endswith(
            ('.jpg', '.jpeg', '.png')
        )
    ]

    files_count = min(files_max_count, len(files))

    image_box = []

    # Читаем изображения в список
    for file_i in range(files_count):

        filename = os.path.join(
            dir_name,
            files[file_i]
        )

        with Image.open(filename) as img:
            image_box.append(
                img.resize((width, height)).convert('RGB')
            )

    return files_count, image_box


# Возвращаем результаты работы нейронной сети
def getresult(image_box):

    import numpy as np
    from keras.applications.resnet_v2 import decode_predictions

    if not image_box:
        return []

    # Загружаем модель при первом обращении
    model = load_model()

    files_count = len(image_box)
    images_resized = [[]] * files_count

    # Подготавливаем изображения
    for i in range(files_count):

        images_resized[i] = np.array(
            image_box[i].resize(
                (width, height)
            ).convert('RGB'),
            dtype=np.float32
        ) / 255.0

    images_resized = np.array(
        images_resized,
        dtype=np.float32
    )

    # Выполняем классификацию изображений
    out_net = model.predict(
        images_resized,
        batch_size=1
    )

    # Получаем наиболее вероятный класс
    decode = decode_predictions(out_net, top=1)

    return decode
