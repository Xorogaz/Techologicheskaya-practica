import tkinter as tk
import math


class Calculator:
    def __init__(self, student_id, root):
        self.root = root
        self.root.title("Калькулятор")
        self.root.resizable(False, False)

        # Вычисление индивидуальных параметров интерфейса
        self.display_lines_count = 2 + self.recursive_digit_sum(student_id)
        self.memory_count = max(2, self.recursive_digit_sum(student_id[-3:]))

        print(f"Дисплей: {self.display_lines_count} строк "
              f"| Память: {self.memory_count} ячеек")

        self.mode = "standard"
        self.current_value = "0"
        self.op_history = []
        self.memory = [0.0] * self.memory_count
        self.first_num = None
        self.pending_op = None
        self.scientific_mode = False

        self.setup_ui()
        self.switch_mode("standard")

        self.root.bind('<Key>', self.handle_keypress)

    def recursive_digit_sum(self, n):
        # Рекурсивно складываем цифры до получения однозначного числа
        s = sum(int(d) for d in str(n))
        return s if s <= 9 else self.recursive_digit_sum(s)

    def handle_keypress(self, event):
        key_map = {
            'KP_0': '0', 'KP_1': '1', 'KP_2': '2', 'KP_3': '3',
            'KP_4': '4', 'KP_5': '5', 'KP_6': '6', 'KP_7': '7',
            'KP_8': '8', 'KP_9': '9', 'KP_Decimal': '.',
            'KP_Add': '+', 'KP_Subtract': '-', 'KP_Multiply': '*',
            'KP_Divide': '/', 'KP_Enter': '=', 'Return': '=', 'Enter': '=',
            'BackSpace': 'C', 'Escape': 'C'
        }
        # Отслеживание символа и системного обозначения нажатой клавиши
        char = event.char
        keysym = event.keysym

        if keysym in key_map:
            self.on_click(key_map[keysym])

        elif char in '0123456789+-*/.=':
            self.on_click(char)

    def setup_ui(self):
        # Поле ввода
        self.display_frame = tk.Frame(self.root, bd=5, relief="sunken")
        self.display_frame.pack(padx=10, pady=10, fill="x")

        self.display_labels = []
        for i in range(self.display_lines_count):
            line = tk.Label(self.display_frame, text="", anchor="e",
                            font=("Arial", 12), bg="white", height=1)
            line.pack(fill="x")
            self.display_labels.append(line)
        self.display_labels[-1].config(font=("Arial", 18, "bold"), text="0")

        # Память стандартная
        self.std_mem_frame = tk.Frame(self.root)
        for op in ['MC', 'MR', 'MS', 'M+', 'M-']:
            # Через лямбду назначается индивидуальное выполнение
            # метода через название кнопок
            btn = tk.Button(self.std_mem_frame, text=op, width=5,
                            height=1, font=("Arial", 10, "bold"),
                            bg="gray", fg="white",
                            command=lambda o=op: self.handle_memory(o, 0))
            btn.pack(side="left", padx=2, pady=5)

        # Сетка стандартных кнопок
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(padx=10, pady=5)
        std_buttons = [
            ('C', 0, 0), ('√', 1, 0), ('x^y', 2, 0), ('/', 3, 0),
            ('7', 0, 1), ('8', 1, 1), ('9', 2, 1), ('*', 3, 1),
            ('4', 0, 2), ('5', 1, 2), ('6', 2, 2), ('-', 3, 2),
            ('1', 0, 3), ('2', 1, 3), ('3', 2, 3), ('+', 3, 3),
            ('+/-', 0, 4), ('0', 1, 4), ('.', 2, 4), ('=', 3, 4)
        ]

        for (text, col, row) in std_buttons:
            btn = tk.Button(self.main_frame, text=text, width=6,
                            height=2, font=("Arial", 11),
                            command=lambda t=text: self.on_click(t))
            btn.grid(row=row, column=col, padx=2, pady=2)

        # Кнопка переключения режима
        self.toggle_btn = tk.Button(self.root, text="Инженерный режим",
                                    command=self.toggle_mode_click)
        self.toggle_btn.pack(fill="x", padx=10, pady=5)

        # Инженерная панель
        self.eng_frame = tk.Frame(self.root)

        eng_buttons = [
            ('F-E', 0, 0), ('y√x', 1, 0), ('lg10', 2, 0)
        ]
        for (text, col, row) in eng_buttons:
            btn = tk.Button(self.eng_frame, text=text, width=8, height=2,
                            command=lambda t=text: self.on_click(t))
            btn.grid(row=row, column=col, padx=2, pady=2)

        # Память инженерная
        self.mem_frame = tk.LabelFrame(self.root,
                                       text="Управление ячейками памяти")
        self.mem_value_labels = []

        for i in range(self.memory_count):
            row_f = tk.Frame(self.mem_frame)
            row_f.pack(fill="x", pady=1)
            tk.Label(row_f, text=f"{i + 1}:", width=3).pack(side="left")

            for op in ['MC', 'MR', 'MS', 'M+', 'M-']:
                # Через лямбду назначается индивидуальное выполнение
                # метода через название кнопок
                # Тут также назначается индивидуальный слот памяти
                btn = tk.Button(
                    row_f,
                    text=op,
                    width=4,
                    font=("Arial", 8),
                    command=lambda o=op, idx=i: self.handle_memory(o, idx)
                )
                btn.pack(side="left", padx=1)

            val_label = tk.Label(row_f, text="0.0", width=12,
                                 anchor="w", font=("Courier", 10))
            val_label.pack(side="left", padx=5)
            self.mem_value_labels.append(val_label)

    def switch_mode(self, mode):
        if mode == "standard":
            self.eng_frame.pack_forget()
            self.mem_frame.pack_forget()

            self.std_mem_frame.pack(padx=10, pady=(0, 5),
                                    before=self.main_frame)

            for i in range(self.display_lines_count - 1):
                self.display_labels[i].pack_forget()
            self.root.geometry("")
        else:
            self.std_mem_frame.pack_forget()

            self.eng_frame.pack(padx=10, pady=5)
            self.mem_frame.pack(padx=10, pady=5, fill="x")

            for line in self.display_labels:
                line.pack(fill="x")
            self.root.geometry("")

    def toggle_mode_click(self):
        if self.mode == "standard":
            self.mode = "engineering"
            self.toggle_btn.config(text="Обычный режим")
            self.switch_mode("engineering")
        else:
            self.mode = "standard"
            self.toggle_btn.config(text="Инженерный режим")
            self.switch_mode("standard")

    def on_click(self, char):
        if char == '.':
            if char not in self.current_value:
                self.current_value += char
        if char.isdigit():
            if self.current_value == "0":
                self.current_value = char
            else:
                self.current_value += char
        elif char == 'C':
            self.current_value = "0"
            self.first_num = None
            self.pending_op = None
            self.op_history = []
        elif char == '+/-':
            if self.current_value.startswith('-'):
                self.current_value = self.current_value[1:]
            else:
                self.current_value = '-' + self.current_value
        elif char in ['+', '-', '*', '/', 'x^y', 'y√x']:
            if self.pending_op is not None:
                self.calculate()
            else:
                self.first_num = float(self.current_value)
            self.pending_op = char
            self.current_value = "0"
        elif char == 'lg10':
            try:
                res = math.log10(float(self.current_value))
                self.update_history(f"lg({self.current_value}) = {res}")
                self.current_value = str(res)
            except ValueError:
                self.current_value = "Недопустимое значение"
        elif char == 'F-E':
            self.scientific_mode = not self.scientific_mode
        elif char == '√':
            try:
                res = math.sqrt(float(self.current_value))
                self.update_history(f"√({self.current_value}) = {res}")
                self.current_value = str(res)
            except ValueError:
                self.current_value = "Недопустимое значение"
        elif char == '=':
            self.calculate()

        self.update_display()

    def calculate(self):
        if self.pending_op is None:
            return
        try:
            second_num = float(self.current_value)
            if self.pending_op == '+':
                res = self.first_num + second_num
            elif self.pending_op == '-':
                res = self.first_num - second_num
            elif self.pending_op == '*':
                res = self.first_num * second_num
            elif self.pending_op == '/':
                if second_num == 0:
                    raise ZeroDivisionError
                res = self.first_num / second_num
            elif self.pending_op == 'x^y':
                res = self.first_num ** second_num
            elif self.pending_op == 'y√x':
                if second_num == 0:
                    res = 0
                else:
                    res = self.first_num ** (1 / second_num)

            history_entry = (f"{self.first_num} "
                             f"{self.pending_op} {second_num} = {res}")
            self.update_history(history_entry)
            self.current_value = str(res)
            self.first_num = res
            self.pending_op = None
        except ZeroDivisionError:
            self.current_value = "Деление на 0!"
        except ValueError:
            self.current_value = "Недопустимое значение"
        except Exception:
            self.current_value = "Ошибка вычисления"

    def handle_memory(self, op, idx):
        try:
            val = float(self.current_value)
            if op == 'MS':
                self.memory[idx] = val
            elif op == 'MR':
                self.current_value = str(self.memory[idx])
            elif op == 'MC':
                self.memory[idx] = 0.0
            elif op == 'M+':
                self.memory[idx] += val
            elif op == 'M-':
                self.memory[idx] -= val

            self.update_display()

            # Если в памяти хранится ровное целое число, убираем .0 в конце для красоты вывода
            if (hasattr(self, 'mem_value_labels') and
                    len(self.mem_value_labels) > idx):
                display_val = self.memory[idx]
                if display_val.is_integer():
                    display_val = int(display_val)
                self.mem_value_labels[idx].config(text=str(display_val))

        except ValueError:
            pass

    def update_history(self, text):
        self.op_history.append(text)
        if len(self.op_history) >= self.display_lines_count:
            self.op_history.pop(0)

    def update_display(self):
        for i, text in enumerate(self.op_history):
            if i < len(self.display_labels) - 1:
                self.display_labels[self.display_lines_count-i-2].config(text=text)

        if not self.op_history:
            for i in range(len(self.display_labels) - 1):
                self.display_labels[i].config(text="")

        val = self.current_value
        if self.scientific_mode:
            try:
                val = "{:.2e}".format(float(val))
            except ValueError:
                pass
        self.display_labels[-1].config(text=val)


if __name__ == "__main__":
    root = tk.Tk()
    app = Calculator('70230198', root)
    root.mainloop()