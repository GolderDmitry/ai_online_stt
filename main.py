import sys
import os
import wave
import json
import datetime
import pyaudio
from vosk import Model, KaldiRecognizer

# Настройки
MODEL_PATH = "model"  # Путь к папке с моделью
OUTPUT_FILE = "transcript.log"  # Имя файла для сохранения
SAMPLE_RATE = 16000  # Частота дискретизации (стандарт для Vosk)


def main():
    # 1. Проверка наличия моделиssh://git@sysadmin-git.bifit.int:29418/golder/sales-report.git
    if not os.path.exists(MODEL_PATH):
        print(f"Ошибка: Папка с моделью '{MODEL_PATH}' не найдена!")
        print("Скачайте модель с https://alphacephei.com/vosk/models и распакуйте в папку проекта.")
        sys.exit(1)

    print("Инициализация модели...")
    model = Model(MODEL_PATH)
    rec = KaldiRecognizer(model, SAMPLE_RATE)

    # 2. Настройка микрофона
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=SAMPLE_RATE,
                    input=True,
                    frames_per_buffer=4000)

    stream.start_stream()
    print("Слушаю микрофон... (Нажмите Ctrl+C для остановки)")

    # 3. Основной цикл распознавания
    try:
        while True:
            data = stream.read(4000, exception_on_overflow=False)

            # Если поток пуст (например, микрофон отключен), пропускаем
            if len(data) == 0:
                break

            # Обработка звука
            if rec.AcceptWaveform(data):
                # Получаем результат распознавания (JSON)
                result = json.loads(rec.Result())
                text = result.get('text', '')

                if text:
                    # Получаем текущее время
                    now = datetime.datetime.now()
                    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

                    # Формируем строку лога
                    log_entry = f"[{timestamp}] {text}"

                    # Вывод в консоль
                    print(log_entry)

                    # Запись в файл
                    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
                        f.write(log_entry + "\n")

            # (Опционально) Можно обрабатывать partial results для отображения текста в реальном времени,
            # пока фраза еще не закончена, но для чистого лога лучше ждать конца фразы.

    except KeyboardInterrupt:
        print("\nОстановка записи...")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()
        print("Программа завершена.")


if __name__ == "__main__":
    main()