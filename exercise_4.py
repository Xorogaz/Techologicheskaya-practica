import tkinter as tk
from tkinter import messagebox
import random


class HanoiApp:
    def __init__(self, root, student_id="70230198"):
        self.root = root
        self.root.title("Модифицированные Ханойские башни - "
                        "Идентификатор студента: " + student_id)
        self.root.geometry("1280x900")

        # Граф перемещений дисков
        self.peg_graph = {
            0: [1, 2], 1: [0, 2], 2: [0, 1, 3], 3: [2, 4],
            4: [3, 5], 5: [4, 6, 7], 6: [5, 7], 7: [5, 6]
        }

        self.id_str = student_id
        self.spindle_counts = [int(d) for d in self.id_str]

        self.initial_state = [[] for _ in range(8)]
        self.colors = {}

        # Назначение диаметров и цветов
        for i, count in enumerate(self.spindle_counts):
            for n in range(count):
                diameter = (8 - i) * 10 + n + 1
                self.initial_state[i].append(diameter)
                if diameter not in self.colors:
                    self.colors[diameter] = (f"#{random.randint(50, 220):02x}"
                                             f"{random.randint(50, 220):02x}"
                                             f"{random.randint(50, 220):02x}")

        self.paths_cache = {}
        self.checkpoints = {}
        self.total_iterations = 0

        self.loading_label = tk.Label(root, text="Перемещаю диски, ждите...",
                                      font=("Arial", 22))
        self.loading_label.pack(expand=True)
        self.root.update()

        self.calculation()
        self.loading_label.destroy()

        self.setup_ui()
        self.draw_iteration(0)

    def get_path(self, start, end):
        if (start, end) in self.paths_cache:
            return self.paths_cache[(start, end)]
        queue = [[start]]
        visited = {start}
        while queue:
            path = queue.pop(0)
            if path[-1] == end:
                self.paths_cache[(start, end)] = path
                return path
            for neighbor in self.peg_graph[path[-1]]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(path + [neighbor])
        return []

    def find_peg(self, disk, state):
        for p in range(8):
            if disk in state[p]:
                return p
        return -1

    def find_safe_peg(self, disk, state, avoid_indices, target_peg=7):
        valid = []
        for p in range(8):
            if p in avoid_indices:
                continue

            # Если шпиндель пустой, даем небольшой приоритет
            if not state[p]:
                score = 10 if p == target_peg else 0
                valid.append((p, score))

            # Если диск можно положить по правилам Ханойских башен
            elif state[p][0] > disk:
                score = state[p][0] - disk
                # Стремимся к целевому шпинделю
                if p == target_peg:
                    score += 1000
                valid.append((p, score))

        if valid:
            valid.sort(key=lambda x: x[1])
            return valid[0][0]

        for p in range(8):
            if p not in avoid_indices:
                return p
        return 0

    def move_disk_to_peg_gen(self, disk, target, state, protected_disks):
        while True:
            curr = self.find_peg(disk, state)
            if curr == target:
                break

            path = self.get_path(curr, target)
            next_p = path[1]

            avoid = [curr, next_p]

            # Снятие мешающих сверху дисков
            if state[curr][0] != disk:
                blocker = state[curr][0]
                safe = self.find_safe_peg(blocker, state,
                                          avoid, target_peg=target)
                yield from self.move_disk_to_peg_gen(blocker,
                                                     safe,
                                                     state,
                                                     protected_disks)
                continue

            # Расчистка пути
            if state[next_p] and state[next_p][0] < disk:
                blocker = state[next_p][0]

                if blocker in protected_disks:
                    alt_neighbors = [n for n in self.peg_graph[curr]
                                     if n != next_p]
                    if alt_neighbors:
                        next_p = alt_neighbors[0]

                safe = self.find_safe_peg(blocker, state,
                                          avoid, target_peg=target)
                yield from self.move_disk_to_peg_gen(blocker, safe,
                                                     state, protected_disks)
                continue

            d = state[curr].pop(0)
            state[next_p].insert(0, d)
            yield (d, curr, next_p)

    def calculation(self):
        sim_state = [list(s) for s in self.initial_state]
        self.checkpoints[0] = [list(s) for s in sim_state]
        count = 0
        gen = self.solve_full_gen(sim_state)
        # Прохождение генератора решения, с сохранением состояния
        # шпинделей с дисками каждые 500 итераций, для экономии памяти
        for _ in gen:
            count += 1
            if count % 500 == 0:
                self.checkpoints[count] = [list(s) for s in sim_state]
        self.total_iterations = count

    def solve_full_gen(self, state):
        all_disks = []
        for s in state:
            all_disks.extend(s)
        all_disks.sort(reverse=True)

        protected_disks = set()

        for d in all_disks:
            # Запуск генератора yield
            yield from self.move_disk_to_peg_gen(d, 7, state, protected_disks)
            protected_disks.add(d)

    def setup_ui(self):
        self.canvas = tk.Canvas(self.root, bg="white", width=1200, height=550)
        self.canvas.pack(pady=20)

        self.label_iter = tk.Label(self.root, text="Итерация 0",
                                   font=("Arial", 18, "bold"))
        self.label_iter.pack()

        ctrl_frame = tk.Frame(self.root)
        ctrl_frame.pack(pady=20)

        tk.Button(ctrl_frame, text="Начало", width=10, height=2,
                  command=lambda: self.draw_iteration(0)
                  ).grid(row=0, column=0, padx=10, rowspan=2)

        self.pct_entries = []
        default_pcts = [self.id_str[0:2], self.id_str[2:4],
                        self.id_str[4:6], self.id_str[6:8]]

        for i in range(4):
            frame = tk.Frame(ctrl_frame)
            frame.grid(row=0, column=1 + i, padx=10)
            ent = tk.Entry(frame, width=5, justify='center',
                           font=("Arial", 12))
            ent.insert(0, default_pcts[i])
            ent.pack()
            self.pct_entries.append(ent)
            tk.Button(frame, text=f"П. {i + 1}", width=5,
                      command=lambda idx=i: self.go_to_pct(idx)).pack(pady=5)

        tk.Button(ctrl_frame, text="Окончание", width=10, height=2,
                  command=lambda: self.draw_iteration(self.total_iterations)
                  ).grid(row=0, column=5, padx=10, rowspan=2)

    def go_to_pct(self, idx):
        try:
            val = float(self.pct_entries[idx].get())
            it = (val / 100.0) * self.total_iterations
            self.draw_iteration(it)
        except ValueError:
            messagebox.showerror("Ошибка", "Введите число процентов")

    def draw_iteration(self, it_num):
        it_num = max(0, min(it_num, self.total_iterations))
        floor_it = int(it_num)

        checkpoints = sorted(self.checkpoints.keys())
        start_cp = 0
        for k in checkpoints:
            if k <= floor_it:
                start_cp = k
            else:
                break

        current_state = [list(s) for s in self.checkpoints[start_cp]]
        gen = self.solve_full_gen(current_state)

        for _ in range(start_cp, floor_it):
            if len(current_state[-1]) == sum(self.spindle_counts):
                break
            next(gen)
        if it_num == self.total_iterations:
            while len(current_state[-1]) != sum(self.spindle_counts):
                next(gen)
                it_num += 1
            self.total_iterations = it_num

        moving_disk_info = None
        if it_num > floor_it:
            try:
                next_move = next(gen)
                moving_disk_info = next_move
            except StopIteration:
                pass

        self.render(current_state, it_num, moving_disk_info)

    def render(self, state, it_num, moving_disk_info):
        self.canvas.delete("all")
        self.canvas.create_rectangle(50, 500, 1150, 520, fill="#8B4513")

        spindle_x = [100 + i * 140 for i in range(8)]
        for i, x in enumerate(spindle_x):
            self.canvas.create_rectangle(x - 5, 100, x + 5, 500,
                                         fill="#D2B48C")
            self.canvas.create_text(x, 535, text=str(8 - i),
                                    font=("Arial", 12, "bold"))

        disk_h = 12
        for s_idx, stack in enumerate(state):
            for d_idx, diam in enumerate(reversed(stack)):
                if moving_disk_info and diam == moving_disk_info[0]:
                    continue
                y = 500 - (d_idx + 1) * disk_h
                self.draw_disk(spindle_x[s_idx], y, diam)

        # Если рисуемая итерация дробная, то диск рисуется в воздухе
        # Примерно вычисляется местоположение в воздухе
        if moving_disk_info:
            diam, f_idx, t_idx = moving_disk_info
            frac = it_num - int(it_num)
            curr_x = spindle_x[f_idx] + (spindle_x[t_idx] -
                                         spindle_x[f_idx]) * frac
            self.draw_disk(curr_x, 50, diam)

        text = (f"Итерация {it_num:.3f}" if it_num % 1 != 0
                else f"Итерация {int(it_num)}")
        self.label_iter.config(text=text)

    def draw_disk(self, x, y, diam):
        w = diam
        h = 12
        color = self.colors.get(diam, "grey")
        self.canvas.create_rectangle(x - w / 2, y, x + w / 2, y + h,
                                     fill=color, outline="black")
        self.canvas.create_text(x, y + h / 2, text=str(diam),
                                fill="white", font=("Arial", 8, "bold"))


if __name__ == "__main__":
    root = tk.Tk()
    app = HanoiApp(root, "70230198")
    root.mainloop()
