import sys
from collections import Counter
import string
import os

FILE_IN = "resourse_1.txt"
FILE_OUT = "result.txt"


def main():
    if not os.path.exists(FILE_IN):
        print(f"Ошибка: файл {FILE_IN} не найден в текущей папке.",
              file=sys.stderr)
        sys.exit(1)

    with open(FILE_IN, "r", encoding="utf-8") as f:
        text = f.read()
    # Удаление знаков препинания и перевод в нижний регистр
    translator = str.maketrans("", "", string.punctuation)
    clean_text = text.translate(translator)
    words = clean_text.lower().split()
    counter = Counter(words)

    # Использую отрицательное значение частоты, чтобы стандартная
    # сортировка сначала выстраивала элементы по убыванию частоты,
    # а при совпадении - по алфавиту
    item_list = [(-freq, word) for word, freq in counter.items()]
    item_list.sort()

    # Проверка аргумента вывода в консоль и затем вывод с возвращением
    # положительного знака частоты слов
    if len(sys.argv) > 1 and sys.argv[1] == "-c":
        for freq, word in item_list:
            print(f"{word} {-freq}")
    else:
        with open(FILE_OUT, "w", encoding="utf-8") as f:
            for freq, word in item_list:
                f.write(f"{word} {-freq}\n")
        print(f"Результат записан в файл {FILE_OUT}")


if __name__ == "__main__":
    main()
