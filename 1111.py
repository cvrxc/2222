import tkinter as tk
import random

# Константы игры
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
CELL_SIZE = 30
GAME_WIDTH = BOARD_WIDTH * CELL_SIZE
GAME_HEIGHT = BOARD_HEIGHT * CELL_SIZE
PREVIEW_SIZE = 120

# Фигуры Тетриса (координаты клеток относительно центра)
SHAPES = {
    'I': [(0, -1), (0, 0), (0, 1), (0, 2)],
    'O': [(0, 0), (0, 1), (1, 0), (1, 1)],
    'T': [(-1, 0), (0, 0), (1, 0), (0, 1)],
    'S': [(0, 0), (1, 0), (0, 1), (-1, 1)],
    'Z': [(0, 0), (-1, 0), (0, 1), (1, 1)],
    'L': [(-1, 0), (0, 0), (1, 0), (1, 1)],
    'J': [(-1, 0), (0, 0), (1, 0), (-1, 1)]
}

SHAPES_COLORS = {
    'I': '#00e5f0',  # Циан
    'O': '#f0e000',  # Жёлтый
    'T': '#c000f0',  # Фиолетовый
    'S': '#00f000',  # Зелёный
    'Z': '#f00000',  # Красный
    'L': '#f0a000',  # Оранжевый
    'J': '#0000f0'   # Синий
}

class Tetris:
    def __init__(self, root):
        self.root = root
        self.root.title("Тетрис")
        self.root.geometry(f"{GAME_WIDTH + PREVIEW_SIZE + 100}x{GAME_HEIGHT + 50}")
        self.root.configure(bg='#2c2c2c')
        self.root.resizable(False, False)

        # Игровое поле
        self.board = [[0] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)]
        self.current_piece = None
        self.current_shape = None
        self.current_x = 0
        self.current_y = 0
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.game_paused = False

        # Скорость игры (мс на тик)
        self.tick_speed = 500
        self.after_id = None

        # Создание интерфейса
        self.create_widgets()
        self.bind_keys()

        # Запуск игры
        self.start_game()

    def create_widgets(self):
        # Основной игровой холст
        self.canvas = tk.Canvas(
            self.root,
            width=GAME_WIDTH,
            height=GAME_HEIGHT,
            bg='#1a1a1a',
            highlightthickness=0
        )
        self.canvas.place(x=20, y=20)

        # Область предпросмотра
        preview_frame = tk.Frame(self.root, bg='#2c2c2c')
        preview_frame.place(x=GAME_WIDTH + 40, y=20)

        tk.Label(
            preview_frame,
            text="Следующая фигура",
            font=('Arial', 12, 'bold'),
            bg='#2c2c2c',
            fg='white'
        ).pack()

        self.preview_canvas = tk.Canvas(
            preview_frame,
            width=PREVIEW_SIZE,
            height=PREVIEW_SIZE,
            bg='#1a1a1a',
            highlightthickness=1,
            highlightcolor='gray'
        )
        self.preview_canvas.pack(pady=10)

        # Информационная панель
        info_frame = tk.Frame(preview_frame, bg='#2c2c2c')
        info_frame.pack(pady=20)

        self.score_label = tk.Label(
            info_frame,
            text=f"Очки: {self.score}",
            font=('Arial', 14, 'bold'),
            bg='#2c2c2c',
            fg='#00ff00'
        )
        self.score_label.pack(pady=5)

        self.lines_label = tk.Label(
            info_frame,
            text=f"Линии: {self.lines_cleared}",
            font=('Arial', 14, 'bold'),
            bg='#2c2c2c',
            fg='#00ff00'
        )
        self.lines_label.pack(pady=5)

        self.level_label = tk.Label(
            info_frame,
            text=f"Уровень: {self.level}",
            font=('Arial', 14, 'bold'),
            bg='#2c2c2c',
            fg='#00ff00'
        )
        self.level_label.pack(pady=5)

        # Кнопки управления
        button_frame = tk.Frame(self.root, bg='#2c2c2c')
        button_frame.place(x=GAME_WIDTH + 40, y=GAME_HEIGHT - 120)

        self.pause_btn = tk.Button(
            button_frame,
            text="Пауза",
            command=self.toggle_pause,
            font=('Arial', 12),
            bg='#f0a000',
            fg='white',
            width=10
        )
        self.pause_btn.pack(pady=5)

        self.reset_btn = tk.Button(
            button_frame,
            text="Новая игра",
            command=self.reset_game,
            font=('Arial', 12),
            bg='#c000f0',
            fg='white',
            width=10
        )
        self.reset_btn.pack(pady=5)

    def bind_keys(self):
        self.root.bind('<Left>', self.move_left)
        self.root.bind('<Right>', self.move_right)
        self.root.bind('<Down>', self.move_down)
        self.root.bind('<Up>', self.rotate_piece)
        self.root.bind('<space>', self.hard_drop)
        self.root.bind('<p>', lambda e: self.toggle_pause())
        self.root.bind('<Escape>', lambda e: self.reset_game())

    def start_game(self):
        self.generate_new_piece()
        self.game_loop()

    def game_loop(self):
        if not self.game_over and not self.game_paused:
            self.move_down()
            self.after_id = self.root.after(self.tick_speed, self.game_loop)
        elif not self.game_over and self.game_paused:
            self.after_id = self.root.after(100, self.game_loop)
        elif self.game_over:
            self.draw_game_over()

    def generate_new_piece(self):
        # Генерация новой фигуры
        shape_name = random.choice(list(SHAPES.keys()))
        self.current_shape = shape_name
        self.current_piece = SHAPES[shape_name]
        self.current_x = BOARD_WIDTH // 2
        self.current_y = 0

        # Проверка на Game Over
        if self.collision():
            self.game_over = True
            self.draw_game_over()
            return

        # Генерация следующей фигуры для предпросмотра
        if not hasattr(self, 'next_piece'):
            self.next_piece = random.choice(list(SHAPES.keys()))

        self.update_preview()
        self.draw_board()

    def update_preview(self):
        self.preview_canvas.delete('all')
        piece = SHAPES[self.next_piece]
        color = SHAPES_COLORS[self.next_piece]

        # Центрируем фигуру в области предпросмотра
        offset_x = PREVIEW_SIZE // 2
        offset_y = PREVIEW_SIZE // 2
        cell_size = PREVIEW_SIZE // 5

        for x, y in piece:
            px = offset_x + x * cell_size
            py = offset_y + y * cell_size
            self.preview_canvas.create_rectangle(
                px, py, px + cell_size, py + cell_size,
                fill=color, outline='white', width=1
            )

        # Генерируем следующую фигуру после использования текущей
        self.next_piece = random.choice(list(SHAPES.keys()))

    def collision(self):
        for x, y in self.current_piece:
            board_x = self.current_x + x
            board_y = self.current_y + y
            if (board_x < 0 or board_x >= BOARD_WIDTH or
                board_y >= BOARD_HEIGHT or
                (board_y >= 0 and self.board[board_y][board_x])):
                return True
        return False

    def merge_piece(self):
        color = SHAPES_COLORS[self.current_shape]
        for x, y in self.current_piece:
            board_x = self.current_x + x
            board_y = self.current_y + y
            if 0 <= board_y < BOARD_HEIGHT and 0 <= board_x < BOARD_WIDTH:
                self.board[board_y][board_x] = color

        self.clear_lines()
        self.generate_new_piece()

    def clear_lines(self):
        lines_cleared = 0
        for y in range(BOARD_HEIGHT - 1, -1, -1):
            if all(self.board[y][x] for x in range(BOARD_WIDTH)):
                # Удаляем линию
                del self.board[y]
                self.board.insert(0, [0] * BOARD_WIDTH)
                lines_cleared += 1

        if lines_cleared > 0:
            self.lines_cleared += lines_cleared
            # Подсчёт очков
            points = [0, 100, 300, 500, 800]
            self.score += points[min(lines_cleared, 4)]
            # Увеличение уровня каждые 10 линий
            new_level = self.lines_cleared // 10 + 1
            if new_level > self.level:
                self.level = new_level
                self.tick_speed = max(100, 500 - (self.level - 1) * 30)
            self.update_info()

    def move_left(self, event=None):
        if not self.game_over and not self.game_paused:
            self.current_x -= 1
            if self.collision():
                self.current_x += 1
            else:
                self.draw_board()

    def move_right(self, event=None):
        if not self.game_over and not self.game_paused:
            self.current_x += 1
            if self.collision():
                self.current_x -= 1
            else:
                self.draw_board()

    def move_down(self, event=None):
        if not self.game_over and not self.game_paused:
            self.current_y += 1
            if self.collision():
                self.current_y -= 1
                self.merge_piece()
            self.draw_board()

    def rotate_piece(self, event=None):
        if not self.game_over and not self.game_paused:
            # Поворачиваем фигуру на 90 градусов
            rotated = [(-y, x) for x, y in self.current_piece]
            original_piece = self.current_piece
            self.current_piece = rotated
            if self.collision():
                self.current_piece = original_piece
            else:
                self.draw_board()

    def hard_drop(self, event=None):
        if not self.game_over and not self.game_paused:
            while not self.collision():
                self.current_y += 1
            self.current_y -= 1
            self.merge_piece()
            self.draw_board()

    def draw_board(self):
        self.canvas.delete('all')

        # Рисуем сетку
        for y in range(BOARD_HEIGHT):
            for x in range(BOARD_WIDTH):
                x1 = x * CELL_SIZE
                y1 = y * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                if self.board[y][x]:
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2,
                        fill=self.board[y][x],
                        outline='#333333',
                        width=1
                    )
                else:
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2,
                        fill='#1a1a1a',
                        outline='#333333',
                        width=1
                    )

        # Рисуем текущую фигуру
        if self.current_piece and not self.game_over:
            color = SHAPES_COLORS[self.current_shape]
            for x, y in self.current_piece:
                board_x = self.current_x + x
                board_y = self.current_y + y
                if 0 <= board_y < BOARD_HEIGHT:
                    x1 = board_x * CELL_SIZE
                    y1 = board_y * CELL_SIZE
                    x2 = x1 + CELL_SIZE
                    y2 = y1 + CELL_SIZE
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2,
                        fill=color,
                        outline='white',
                        width=2
                    )

    def draw_game_over(self):
        self.canvas.create_text(
            GAME_WIDTH // 2,
            GAME_HEIGHT // 2,
            text="GAME OVER",
            font=('Arial', 36, 'bold'),
            fill='red'
        )
        self.canvas.create_text(
            GAME_WIDTH // 2,
            GAME_HEIGHT // 2 + 50,
            text="Нажмите 'Новая игра'",
            font=('Arial', 16),
            fill='white'
        )

    def update_info(self):
        self.score_label.config(text=f"Очки: {self.score}")
        self.lines_label.config(text=f"Линии: {self.lines_cleared}")
        self.level_label.config(text=f"Уровень: {self.level}")

    def toggle_pause(self):
        if not self.game_over:
            self.game_paused = not self.game_paused
            if self.game_paused:
                self.pause_btn.config(text="Продолжить")
                self.canvas.create_text(
                    GAME_WIDTH // 2,
                    GAME_HEIGHT // 2,
                    text="ПАУЗА",
                    font=('Arial', 48, 'bold'),
                    fill='yellow',
                    tag="pause_text"
                )
            else:
                self.pause_btn.config(text="Пауза")
                self.canvas.delete("pause_text")

    def reset_game(self):
        # Останавливаем текущий игровой цикл
        if self.after_id:
            self.root.after_cancel(self.after_id)

        # Сброс всех переменных
        self.board = [[0] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.tick_speed = 500
        self.game_over = False
        self.game_paused = False
        self.pause_btn.config(text="Пауза")

        # Генерация новых фигур
        self.next_piece = random.choice(list(SHAPES.keys()))
        self.generate_new_piece()
        self.update_info()

        # Перезапуск игрового цикла
        self.game_loop()

if __name__ == "__main__":
    root = tk.Tk()
    game = Tetris(root)
    root.mainloop()
