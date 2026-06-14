import tkinter as tk
from tkinter import scrolledtext, messagebox
import os
from math import floor

FIRST_CLIENT = "Gurin"
FIRST_BALANCE = 70230198


class Bank:
    def __init__(self):
        self.accounts = {FIRST_CLIENT: FIRST_BALANCE}

    def deposit(self, client, amount):
        if client not in self.accounts:
            self.accounts[client] = 0
        self.accounts[client] += amount
        return f"{client} {self.accounts[client]}"

    def withdraw(self, client, amount):
        if client not in self.accounts:
            self.accounts[client] = 0
        self.accounts[client] -= amount
        return f"{client} {self.accounts[client]}"

    def balance(self, client=None):
        if client:
            if client in self.accounts:
                return f"{client} {self.accounts[client]}"
            else:
                return "NO CLIENT"
        else:
            lines = []
            for client in sorted(self.accounts.keys()):
                lines.append(f"{client} {self.accounts[client]}")
            return "\n".join(lines)

    def transfer(self, client_sender, client_receiver, amount):
        if client_sender not in self.accounts:
            self.accounts[client_sender] = 0
        if client_receiver not in self.accounts:
            self.accounts[client_receiver] = 0

        self.accounts[client_sender] -= amount
        self.accounts[client_receiver] += amount

        return (f"{client_sender} {self.accounts[client_sender]}"
                f"\n{client_receiver} {self.accounts[client_receiver]}")

    def income(self, percent):
        result = []
        for client in sorted(self.accounts.keys()):
            if self.accounts[client] > 0:
                earnings = floor(self.accounts[client] * percent / 100)
                self.accounts[client] += earnings
            result.append(f"{client} {self.accounts[client]}")
        return "\n".join(result)


class BankApp:
    def __init__(self, root):
        self.bank = Bank()
        self.root = root
        self.root.title("Банковская Экспертная Система")

        tk.Label(root, text="Введите команды (по одной на строку):",
                 font=("Arial", 10, "bold")
                 ).pack(anchor="w", padx=10, pady=(10, 0))
        self.input_text = scrolledtext.ScrolledText(root,
                                                    height=12,
                                                    width=80,
                                                    font=("Courier", 10))
        self.input_text.pack(padx=10, pady=5, fill="both", expand=True)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        self.calc_btn = tk.Button(btn_frame, text="РАСЧЁТ",
                                  font=("Arial", 10, "bold"),
                                  bg="green", fg="white",
                                  command=self.execute_commands)
        self.calc_btn.pack(side="left", padx=5)

        self.clear_input_btn = tk.Button(btn_frame, text="Очистить ввод",
                                         command=self.clear_input)
        self.clear_input_btn.pack(side="left", padx=5)

        self.clear_output_btn = tk.Button(btn_frame, text="Очистить вывод",
                                          command=self.clear_output)
        self.clear_output_btn.pack(side="left", padx=5)

        file_frame = tk.Frame(root)
        file_frame.pack(padx=10, pady=5)

        tk.Label(file_frame, text="Имя файла:").pack(side="left")
        self.file_entry = tk.Entry(file_frame, width=40)
        self.file_entry.pack(side="left", padx=5)
        self.load_btn = tk.Button(file_frame, text="Загрузить",
                                  command=self.load_from_file)
        self.load_btn.pack(side="left")

        tk.Label(root, text="Результат выполнения:",
                 font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=10)
        self.output_text = scrolledtext.ScrolledText(root, height=15, width=80,
                                                     font=("Courier", 10),
                                                     state='disabled')
        self.output_text.pack(padx=10, pady=5, fill="both", expand=True)

        self.input_text.bind("<Return>", self.handle_return)

        self.input_text.bind("<Shift-Return>", lambda e: self.load_from_file())

    # Проверка нажатия модификаторов - Shift (0x0001), Ctrl (0x0004)
    def handle_return(self, event):
        if not (event.state & 0x0001) and not (event.state & 0x0004):
            self.execute_commands()
            return "break"

    def append_output(self, text):
        self.output_text.config(state='normal')
        self.output_text.insert("end", text + "\n")
        self.output_text.see("end")
        self.output_text.config(state='disabled')

    def execute_commands(self):
        commands = self.input_text.get("1.0", "end").strip().splitlines()
        if not commands:
            return

        for line in commands:
            line = line.strip()
            if not line:
                continue

            self.append_output(line)

            try:
                line = line.split()

                # Проверка введенных команд и отправка на исполнение
                if line[0] == "DEPOSIT" and len(line) == 3:
                    client = line[1]
                    amount = int(line[2])
                    result = self.bank.deposit(client, amount)
                    self.append_output("    " + result)

                elif line[0] == "WITHDRAW" and len(line) == 3:
                    client = line[1]
                    amount = int(line[2])
                    result = self.bank.withdraw(client, amount)
                    self.append_output("    " + result)

                elif line[0] == "BALANCE":
                    if len(line) == 1:
                        result = self.bank.balance()
                    else:
                        result = self.bank.balance(line[1])
                    for res in result.split('\n'):
                        self.append_output("    " + res)

                elif line[0] == "TRANSFER" and len(line) == 4:
                    client_sender = line[1]
                    client_receiver = line[2]
                    amount = int(line[3])
                    result = self.bank.transfer(client_sender,
                                                client_receiver, amount)
                    for res in result.split('\n'):
                        self.append_output("    " + res)

                elif line[0] == "INCOME" and len(line) == 2:
                    p = float(line[1])
                    result = self.bank.income(p)
                    for res in result.split('\n'):
                        self.append_output("    " + res)

                else:
                    raise ValueError("Неверный формат команды")

                self.append_output(">>>")

            except Exception as e:
                self.append_output(f"    ОШИБКА: {line}")
                self.append_output(f"    {str(e)}")
                self.append_output(">>>")
                break

    def load_from_file(self):
        filename = self.file_entry.get().strip()
        if not filename:
            messagebox.showwarning("Внимание", "Введите имя файла")
            return

        if not os.path.exists(filename):
            messagebox.showerror("Ошибка", f"Файл '{filename}' не найден")
            return

        try:
            with open(filename, "r", encoding="utf-8") as f:
                content = f.read()
            self.input_text.delete("1.0", "end")
            self.input_text.insert("end", content)
            messagebox.showinfo("Успех",
                                f"Команды из файла '{filename}' загружены")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def clear_input(self):
        self.input_text.delete("1.0", "end")

    def clear_output(self):
        self.output_text.config(state='normal')
        self.output_text.delete("1.0", "end")
        self.output_text.config(state='disabled')


if __name__ == "__main__":
    root = tk.Tk()
    app = BankApp(root)
    root.mainloop()
