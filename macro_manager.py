import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import keyboard
import mouse
import threading
import time
from datetime import datetime
import random
import math


class ParticleEffect:
    """Класс для 3D эффектов снега и дождя"""
    def __init__(self, canvas, effect_type='snow'):
        self.canvas = canvas
        self.effect_type = effect_type
        self.particles = []
        self.running = False
        self.max_particles = 100  # Больше частиц для 3D эффекта

    def start(self):
        self.running = True
        self.create_particles()
        self.animate()

    def stop(self):
        self.running = False
        for particle in self.particles:
            self.canvas.delete(particle['id'])
            if 'shadow_id' in particle:
                self.canvas.delete(particle['shadow_id'])
            if 'glow_id' in particle and particle['glow_id']:
                self.canvas.delete(particle['glow_id'])
        self.particles = []

    def create_particles(self):
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        for _ in range(self.max_particles):
            if self.effect_type == 'snow':
                # Мягкий снег - разные слои глубины
                depth = random.uniform(0.3, 1.0)
                size = int(3 + depth * 4)
                pastel_colors = ['#fff4fb', '#ffe6fb', '#f9f0ff', '#fbe8ff']

                particle = {
                    'x': random.randint(0, width),
                    'y': random.randint(-height, 0),
                    'size': size,
                    'speed': 0.6 + depth * 1.6,
                    'depth': depth,
                    'swing': random.uniform(0.2, 0.8),
                    'swing_offset': random.uniform(0, 6.28),
                    'drift': random.uniform(-0.3, 0.3),
                    'twinkle_speed': random.uniform(0.8, 1.6),
                    'twinkle_phase': random.uniform(0, 6.28),
                    'id': None,
                    'glow_id': None
                }

                color = random.choice(pastel_colors)
                glow_color = '#ffffff' if depth > 0.7 else '#ffeefb'

                # Небольшое свечение вокруг снежинки
                glow_size = particle['size'] + int(2 + depth * 2)
                particle['glow_id'] = self.canvas.create_oval(
                    particle['x'] - glow_size // 2,
                    particle['y'] - glow_size // 2,
                    particle['x'] + glow_size // 2,
                    particle['y'] + glow_size // 2,
                    fill=glow_color, outline=''
                )

                particle['id'] = self.canvas.create_oval(
                    particle['x'] - particle['size'] // 2,
                    particle['y'] - particle['size'] // 2,
                    particle['x'] + particle['size'] // 2,
                    particle['y'] + particle['size'] // 2,
                    fill=color, outline=''
                )
            else:  # rain - 3D дождь
                depth = random.uniform(0.4, 1.0)
                length = int(10 + depth * 15)
                width_line = int(1 + depth * 2)

                particle = {
                    'x': random.randint(0, width),
                    'y': random.randint(-height, 0),
                    'length': length,
                    'speed': 10 + depth * 10,
                    'depth': depth,
                    'width': width_line,
                    'id': None,
                    'shadow_id': None
                }

                # Tokyo Ghoul - серый пепел
                if depth > 0.7:
                    color = '#888888'  # Светлый пепел
                elif depth > 0.5:
                    color = '#555555'  # Средний
                else:
                    color = '#333333'  # Темный пепел

                # Тень для 3D эффекта
                if depth > 0.6:
                    particle['shadow_id'] = self.canvas.create_line(
                        particle['x'] + 2, particle['y'] + 2,
                        particle['x'] + 2, particle['y'] + particle['length'] + 2,
                        fill='#000000', width=width_line
                    )

                particle['id'] = self.canvas.create_line(
                    particle['x'], particle['y'],
                    particle['x'], particle['y'] + particle['length'],
                    fill=color, width=width_line
                )

            self.particles.append(particle)

    def animate(self):
        if not self.running:
            return

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        time_offset = time.time()

        for particle in self.particles:
            if self.effect_type == 'snow':
                # Мягкое покачивание снежинок
                swing = math.sin(time_offset + particle['swing_offset']) * particle['swing'] * 15
                particle['x'] += particle.get('drift', 0)
                particle['y'] += particle['speed']

                if particle['y'] > height:
                    particle['y'] = -particle['size']
                    particle['x'] = random.randint(0, width)
                    particle['drift'] = random.uniform(-0.3, 0.3)
                    particle['twinkle_phase'] = random.uniform(0, 6.28)
                    particle['swing_offset'] = random.uniform(0, 6.28)

                twinkle = 0.85 + 0.15 * math.sin(
                    time_offset * particle['twinkle_speed'] + particle['twinkle_phase']
                )
                current_size = max(2, particle['size'] * twinkle)
                glow_size = current_size + int(2 + particle['depth'] * 2)

                x1 = particle['x'] + swing - current_size / 2
                y1 = particle['y'] - current_size / 2
                x2 = x1 + current_size
                y2 = y1 + current_size

                if particle.get('glow_id'):
                    gx1 = particle['x'] + swing - glow_size / 2
                    gy1 = particle['y'] - glow_size / 2
                    gx2 = gx1 + glow_size
                    gy2 = gy1 + glow_size
                    self.canvas.coords(particle['glow_id'], gx1, gy1, gx2, gy2)

                self.canvas.coords(particle['id'], x1, y1, x2, y2)
            else:  # rain
                particle['y'] += particle['speed']

                if particle['y'] > height:
                    particle['y'] = -particle['length']
                    particle['x'] = random.randint(0, width)

                # Обновить тень если есть
                if particle['shadow_id']:
                    self.canvas.coords(
                        particle['shadow_id'],
                        particle['x'] + 2, particle['y'] + 2,
                        particle['x'] + 2, particle['y'] + particle['length'] + 2
                    )

                self.canvas.coords(
                    particle['id'],
                    particle['x'], particle['y'],
                    particle['x'], particle['y'] + particle['length']
                )

        if self.running:
            self.canvas.after(30, self.animate)


class AnimeDialog(tk.Toplevel):
    """Кастомное аниме-диалоговое окно"""
    def __init__(self, parent, title, message, dialog_type="info"):
        super().__init__(parent)
        self.result = None
        self.title("✨ " + title)
        self.geometry("400x250")
        self.configure(bg='#2a1f3d')
        self.resizable(False, False)

        # Center window
        self.transient(parent)
        self.grab_set()

        # Icon and message
        icon_frame = tk.Frame(self, bg='#2a1f3d')
        icon_frame.pack(pady=20)

        icons = {
            "question": "❓",
            "warning": "⚠️",
            "error": "❌",
            "success": "✨",
            "delete": "🗑️",
            "info": "💭"
        }

        icon_label = tk.Label(icon_frame,
                             text=icons.get(dialog_type, "💭"),
                             font=('Segoe UI Emoji', 48),
                             bg='#2a1f3d', fg='#ff6ec7')
        icon_label.pack()

        # Message
        msg_label = tk.Label(self, text=message,
                            font=('Comic Sans MS', 12),
                            bg='#2a1f3d', fg='#ffd6f3',
                            wraplength=350,
                            justify='center')
        msg_label.pack(pady=10)

        # Buttons
        button_frame = tk.Frame(self, bg='#2a1f3d')
        button_frame.pack(pady=20)

        if dialog_type in ["question", "delete"]:
            yes_btn = self.create_anime_button(button_frame, "✨ Да",
                                              lambda: self.on_result(True), '#ff6ec7')
            yes_btn.pack(side='left', padx=10)

            no_btn = self.create_anime_button(button_frame, "💫 Нет",
                                             lambda: self.on_result(False), '#a78bfa')
            no_btn.pack(side='left', padx=10)
        else:
            ok_btn = self.create_anime_button(button_frame, "🌟 OK",
                                             lambda: self.on_result(True), '#ff6ec7')
            ok_btn.pack()

        # Add sparkle effect
        self.create_sparkles()

    def create_anime_button(self, parent, text, command, color):
        btn = tk.Button(parent, text=text, command=command,
                       bg=color, fg='white',
                       font=('Comic Sans MS', 10, 'bold'),
                       relief='flat', cursor='hand2',
                       padx=20, pady=8,
                       borderwidth=0)

        def on_enter(e):
            btn['bg'] = self.lighten_color(color)

        def on_leave(e):
            btn['bg'] = color

        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)

        return btn

    def lighten_color(self, color):
        colors = {
            '#ff6ec7': '#ffb3e6',
            '#a78bfa': '#d4c5ff'
        }
        return colors.get(color, color)

    def create_sparkles(self):
        self.sparkle_canvas = tk.Canvas(self, width=400, height=250,
                                       bg='#2a1f3d', highlightthickness=0)
        self.sparkle_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.sparkle_canvas.lower()

        sparkles = ['✨', '⭐', '💫', '🌟']
        for _ in range(8):
            x = random.randint(20, 380)
            y = random.randint(20, 230)
            sparkle = random.choice(sparkles)
            self.sparkle_canvas.create_text(x, y, text=sparkle,
                                            font=('Segoe UI Emoji', 12),
                                            fill='#a78bfa')

        # Ensure sparkles stay in the background on Windows
        self.after(0, self._lift_dialog_content)

    def _lift_dialog_content(self):
        if hasattr(self, 'sparkle_canvas'):
            self.sparkle_canvas.lower()
            for child in self.winfo_children():
                if child is not self.sparkle_canvas:
                    child.lift()

    def on_result(self, value):
        self.result = value
        self.destroy()

    def show(self):
        self.wait_window()
        return self.result


class MacroManager:
    def __init__(self, root):
        self.root = root
        self.root.title("🩸 Tokyo Ghoul Macro Manager 🩸")
        self.root.geometry("1200x750")

        # Tokyo Ghoul dark background
        self.root.configure(bg='#0a0a0a')

        self.macros = {}
        self.current_category = "Все"
        self.categories = ["Все"]
        self.is_recording = False
        self.current_recording = []
        self.recording_thread = None

        # Particle effect
        self.particle_canvas = None
        self.particle_effect = None
        self.current_effect = 'none'

        self.setup_styles()
        self.create_ui()
        self.load_macros()
        self.start_particle_effect('snow')

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        # Tokyo Ghoul colors
        bg_color = '#0a0a0a'  # Черный фон
        fg_color = '#e0e0e0'  # Светло-серый текст
        accent_color = '#cc0000'  # Кроваво-красный
        surface_color = '#1a1a1a'  # Темно-серый

        style.configure('Title.TLabel',
                       background=bg_color,
                       foreground=accent_color,
                       font=('Arial Black', 28, 'bold'))

        style.configure('Subtitle.TLabel',
                       background=bg_color,
                       foreground='#666666',
                       font=('Arial', 11))

        style.configure('Treeview',
                       background=surface_color,
                       foreground=fg_color,
                       fieldbackground=surface_color,
                       borderwidth=0,
                       font=('Consolas', 10))

        style.configure('Treeview.Heading',
                       background='#2a2a2a',
                       foreground=accent_color,
                       font=('Arial Black', 10, 'bold'))

        style.map('Treeview', background=[('selected', accent_color)])

    def create_ui(self):
        # Tokyo Ghoul header
        header_frame = tk.Frame(self.root, bg='#0a0a0a', pady=20)
        header_frame.pack(fill='x', padx=30)

        # Title with red eyes
        title_container = tk.Frame(header_frame, bg='#0a0a0a')
        title_container.pack()

        eye_left = tk.Label(title_container, text="👁",
                           font=('Segoe UI Emoji', 32),
                           bg='#0a0a0a', fg='#cc0000')
        eye_left.pack(side='left', padx=10)

        title_label = tk.Label(title_container,
                              text="GHOUL MACRO MANAGER",
                              font=('Arial Black', 28, 'bold'),
                              bg='#0a0a0a', fg='#cc0000')
        title_label.pack(side='left')

        eye_right = tk.Label(title_container, text="👁",
                            font=('Segoe UI Emoji', 32),
                            bg='#0a0a0a', fg='#cc0000')
        eye_right.pack(side='left', padx=10)

        # Effect control buttons
        effect_frame = tk.Frame(header_frame, bg='#0a0a0a')
        effect_frame.pack(pady=(10, 0))

        self.create_small_button(effect_frame, "🩸 Кровь",
                                lambda: self.start_particle_effect('snow')).pack(side='left', padx=5)
        self.create_small_button(effect_frame, "💀 Пепел",
                                lambda: self.start_particle_effect('rain')).pack(side='left', padx=5)
        self.create_small_button(effect_frame, "⚫ Выкл",
                                lambda: self.start_particle_effect('none')).pack(side='left', padx=5)

        subtitle_label = tk.Label(header_frame,
                                 text="⚠️ Автоматизация для гулей ⚠️",
                                 font=('Arial', 12),
                                 bg='#0a0a0a', fg='#666666')
        subtitle_label.pack(pady=(5, 0))

        # Blood red separator
        separator = tk.Canvas(self.root, height=3, bg='#0a0a0a',
                            highlightthickness=0)
        separator.pack(fill='x', padx=30)
        separator.create_line(0, 1, 1200, 1, fill='#cc0000', width=3)

        # Main container
        main_container = tk.Frame(self.root, bg='#0a0a0a')
        main_container.pack(fill='both', expand=True, padx=30, pady=20)

        # Left panel
        left_panel = self.create_left_panel(main_container)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 15))

        # Right panel
        right_panel = self.create_right_panel(main_container)
        right_panel.pack(side='right', fill='y')

        # Background canvas for particle effects (created last, then lowered)
        self.particle_canvas = tk.Canvas(self.root, bg='#0a0a0a',
                                        highlightthickness=0)
        self.particle_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        # Raise all other widgets above canvas using tkraise
        # (separator is already above as it was created after particle_canvas)
        header_frame.tkraise()
        main_container.tkraise()

    def create_small_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, command=command,
                       bg='#1a1a1a', fg='#999999',
                       font=('Arial', 9, 'bold'),
                       relief='flat', cursor='hand2',
                       padx=15, pady=5,
                       borderwidth=1)

        def on_enter(e):
            btn['bg'] = '#cc0000'
            btn['fg'] = '#ffffff'

        def on_leave(e):
            btn['bg'] = '#1a1a1a'
            btn['fg'] = '#999999'

        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)

        return btn

    def start_particle_effect(self, effect_type):
        if self.particle_effect:
            self.particle_effect.stop()
            self.particle_effect = None

        self.current_effect = effect_type

        if effect_type != 'none':
            # Update canvas size
            self.particle_canvas.update()
            self.particle_effect = ParticleEffect(self.particle_canvas, effect_type)
            self.particle_effect.start()

    def create_left_panel(self, parent):
        # Tokyo Ghoul dark panel
        frame = tk.Frame(parent, bg='#1a1a1a', relief='solid', bd=1, highlightbackground='#cc0000', highlightthickness=1)

        # Header with category selector
        header = tk.Frame(frame, bg='#1a1a1a', pady=15, padx=20)
        header.pack(fill='x')

        header_label = tk.Label(header, text="💀 МАКРОСЫ",
                               bg='#1a1a1a', fg='#cc0000',
                               font=('Arial Black', 14, 'bold'))
        header_label.pack(side='left')

        # Category selector
        self.category_var = tk.StringVar(value="Все")
        category_menu = ttk.Combobox(header, textvariable=self.category_var,
                                    values=self.categories,
                                    state='readonly', width=15,
                                    font=('Comic Sans MS', 9))
        category_menu.pack(side='left', padx=10)
        category_menu.bind('<<ComboboxSelected>>', self.on_category_change)

        # Add category button
        add_cat_btn = tk.Button(header, text="➕",
                               command=self.add_category,
                               bg='#ff6ec7', fg='white',
                               font=('Comic Sans MS', 10, 'bold'),
                               relief='flat', cursor='hand2',
                               padx=8, pady=2)
        add_cat_btn.pack(side='left', padx=2)

        # Macro count badge
        self.count_label = tk.Label(header, text="0",
                                    bg='#ff6ec7', fg='white',
                                    font=('Comic Sans MS', 10, 'bold'),
                                    padx=10, pady=2)
        self.count_label.pack(side='right')

        # Treeview with custom colors
        tree_frame = tk.Frame(frame, bg='#2a1f3d')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))

        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side='right', fill='y')

        self.macro_tree = ttk.Treeview(tree_frame,
                                       columns=('category', 'hotkey', 'actions', 'created'),
                                       show='tree headings',
                                       yscrollcommand=scrollbar.set,
                                       selectmode='browse')

        self.macro_tree.heading('#0', text='💖 Название')
        self.macro_tree.heading('category', text='📁 Категория')
        self.macro_tree.heading('hotkey', text='⌨️ Горячая клавиша')
        self.macro_tree.heading('actions', text='⚡ Действия')
        self.macro_tree.heading('created', text='📅 Создан')

        self.macro_tree.column('#0', width=180)
        self.macro_tree.column('category', width=100)
        self.macro_tree.column('hotkey', width=120)
        self.macro_tree.column('actions', width=80)
        self.macro_tree.column('created', width=120)

        self.macro_tree.pack(fill='both', expand=True)
        scrollbar.config(command=self.macro_tree.yview)

        self.macro_tree.bind('<Double-Button-1>', self.on_macro_double_click)
        self.macro_tree.bind('<Button-3>', self.show_context_menu)

        # Context menu
        self.context_menu = tk.Menu(self.macro_tree, tearoff=0,
                                    bg='#2a1f3d', fg='#ffd6f3',
                                    activebackground='#ff6ec7',
                                    activeforeground='white',
                                    font=('Comic Sans MS', 10))
        self.context_menu.add_command(label="▶️ Запустить", command=self.play_macro)
        self.context_menu.add_command(label="✏️ Переименовать", command=self.rename_macro)
        self.context_menu.add_command(label="📁 Сменить категорию", command=self.change_macro_category)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🗑️ Удалить", command=self.delete_macro)

        return frame

    def create_right_panel(self, parent):
        frame = tk.Frame(parent, bg='#1a1a1a', width=400, relief='solid', bd=1, highlightbackground='#cc0000', highlightthickness=1)

        # Recording section - Tokyo Ghoul style
        rec_section = self.create_kawaii_section(frame, "🩸 ЗАПИСЬ")
        rec_section.pack(fill='x', pady=(0, 15))

        # BIG Recording button
        self.rec_button = self.create_gradient_button(
            rec_section, "🔴 НАЧАТЬ ЗАПИСЬ",
            self.toggle_recording, '#cc0000', '#ff0000',
            pady=15, padx=20, fill='x'
        )

        self.status_label = tk.Label(rec_section, text="⚠️ ГОТОВ К ЗАПИСИ",
                                    bg='#1a1a1a', fg='#666666',
                                    font=('Arial', 11, 'bold'))
        self.status_label.pack(pady=(0, 15))

        # Dark input fields
        name_frame = self.create_input_field(rec_section, "💀 Название:",
                                            "Новый макрос")
        name_frame.pack(fill='x', padx=20, pady=(0, 15))
        self.name_entry = name_frame.entry

        # Category selector for new macro
        cat_frame = tk.Frame(rec_section, bg='#1a1a1a')
        cat_frame.pack(fill='x', padx=20, pady=(0, 15))

        tk.Label(cat_frame, text="📁 Категория:", bg='#1a1a1a',
                fg='#999999', font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 5))

        self.new_category_var = tk.StringVar(value="Все")
        self.new_category_combo = ttk.Combobox(cat_frame, textvariable=self.new_category_var,
                                              values=self.categories,
                                              state='readonly',
                                              font=('Consolas', 10))
        self.new_category_combo.pack(fill='x', ipady=4)

        hotkey_frame = self.create_input_field(rec_section, "⌨️ Горячая клавиша:",
                                              "ctrl+shift+1")
        hotkey_frame.pack(fill='x', padx=20, pady=(0, 15))
        self.hotkey_entry = hotkey_frame.entry

        # Save button
        self.save_button = self.create_gradient_button(
            rec_section, "💾 СОХРАНИТЬ",
            self.save_current_macro, '#333333', '#555555',
            pady=10, padx=20, fill='x'
        )
        self.save_button.config(state='disabled')

        # Separator
        self.create_separator(frame)

        # Control section
        control_section = self.create_kawaii_section(frame, "⚔️ УПРАВЛЕНИЕ")
        control_section.pack(fill='x', pady=(0, 15))

        self.create_gradient_button(control_section, "▶️ ЗАПУСТИТЬ",
                                    self.play_macro, '#333333', '#555555',
                                    pady=5, padx=20, fill='x')

        self.create_gradient_button(control_section, "🗑️ УДАЛИТЬ",
                                    self.delete_macro, '#cc0000', '#ff0000',
                                    pady=5, padx=20, fill='x')

        self.create_gradient_button(control_section, "💀 УДАЛИТЬ ВСЁ",
                                    self.delete_all_macros, '#660000', '#990000',
                                    pady=5, padx=20, fill='x')

        # Separator
        self.create_separator(frame)

        # File operations
        file_section = self.create_kawaii_section(frame, "📁 Файлы")
        file_section.pack(fill='x')

        self.create_gradient_button(file_section, "💾 Сохранить",
                                    self.save_macros_silent, '#ffd93d', '#ffed4e',
                                    pady=5, padx=20, fill='x')

        self.create_gradient_button(file_section, "📂 Загрузить",
                                    self.load_macros_file, '#6bcf7f', '#8ae99c',
                                    pady=5, padx=20, fill='x')

        self.create_gradient_button(file_section, "📤 Экспорт",
                                    self.export_macros, '#a78bfa', '#c4a7e7',
                                    pady=5, padx=20, fill='x')

        return frame

    def create_kawaii_section(self, parent, title):
        section = tk.Frame(parent, bg='#1a1a1a')

        title_label = tk.Label(section, text=title, bg='#1a1a1a',
                              fg='#cc0000', font=('Arial Black', 12, 'bold'))
        title_label.pack(anchor='w', padx=20, pady=(15, 10))

        return section

    def create_input_field(self, parent, label_text, placeholder):
        container = tk.Frame(parent, bg='#1a1a1a')

        label = tk.Label(container, text=label_text, bg='#1a1a1a',
                        fg='#999999', font=('Arial', 10, 'bold'))
        label.pack(anchor='w', pady=(0, 5))

        entry = tk.Entry(container, bg='#0a0a0a', fg='#e0e0e0',
                        font=('Consolas', 11), relief='solid',
                        insertbackground='#cc0000',
                        borderwidth=1,
                        highlightbackground='#333333',
                        highlightcolor='#cc0000',
                        highlightthickness=1)
        entry.pack(fill='x', ipady=8)
        entry.insert(0, placeholder)

        # Add focus effects
        def on_focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
            entry.config(bg='#1a1a1a', highlightbackground='#cc0000')

        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, placeholder)
            entry.config(bg='#0a0a0a', highlightbackground='#333333')

        entry.bind('<FocusIn>', on_focus_in)
        entry.bind('<FocusOut>', on_focus_out)

        container.entry = entry
        return container

    def create_gradient_button(self, parent, text, command, color1, color2, **pack_options):
        btn_frame = tk.Frame(parent, bg=color1, relief='solid', bd=1,
                             highlightbackground='#000000')
        if pack_options:
            btn_frame.pack(**pack_options)
        else:
            btn_frame.pack(fill='x', padx=20, pady=5)

        btn = tk.Button(btn_frame, text=text, command=command,
                       bg=color1, fg='#ffffff',
                       font=('Arial Black', 11, 'bold'),
                       relief='flat', cursor='hand2',
                       activebackground=color2,
                       activeforeground='#ffffff',
                       padx=20, pady=12,
                       borderwidth=0)
        btn.pack(fill='both', expand=True)

        def on_enter(e):
            btn['bg'] = color2
            btn_frame['bg'] = color2

        def on_leave(e):
            btn['bg'] = color1
            btn_frame['bg'] = color1

        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)

        return btn

    def create_separator(self, parent):
        sep_frame = tk.Frame(parent, bg='#1a1a1a', height=30)
        sep_frame.pack(fill='x', pady=10)

        canvas = tk.Canvas(sep_frame, height=2, bg='#1a1a1a',
                          highlightthickness=0)
        canvas.pack(fill='x', padx=20)

        # Blood red line
        canvas.create_line(0, 1, 400, 1, fill='#660000', width=2)

    def show_anime_dialog(self, title, message, dialog_type="info"):
        dialog = AnimeDialog(self.root, title, message, dialog_type)
        return dialog.show()

    def add_category(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Новая категория")
        dialog.geometry("350x150")
        dialog.configure(bg='#2a1f3d')
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Название категории:",
                bg='#2a1f3d', fg='#ffd6f3',
                font=('Comic Sans MS', 11)).pack(pady=15)

        entry = tk.Entry(dialog, bg='#3e2f5b', fg='#ffd6f3',
                        font=('Segoe UI', 11), relief='flat',
                        insertbackground='#ff6ec7')
        entry.pack(padx=20, fill='x', ipady=5)
        entry.focus()

        def on_ok():
            cat_name = entry.get().strip()
            if cat_name and cat_name not in self.categories:
                self.categories.append(cat_name)
                self.category_var.set(cat_name)
                # Update comboboxes
                values = self.categories
                self.new_category_combo['values'] = values
                self.new_category_var.set(cat_name)
                self.save_macros_silent()
            dialog.destroy()

        btn = tk.Button(dialog, text="✨ OK", command=on_ok,
                       bg='#ff6ec7', fg='white',
                       font=('Comic Sans MS', 10, 'bold'),
                       relief='flat', cursor='hand2',
                       padx=20, pady=8)
        btn.pack(pady=15)

        entry.bind('<Return>', lambda e: on_ok())

    def on_category_change(self, event=None):
        self.current_category = self.category_var.get()
        self.refresh_macro_list()

    def change_macro_category(self):
        selection = self.macro_tree.selection()
        if not selection:
            return

        item = self.macro_tree.item(selection[0])
        macro_name = item['text']

        dialog = tk.Toplevel(self.root)
        dialog.title("📁 Сменить категорию")
        dialog.geometry("350x150")
        dialog.configure(bg='#2a1f3d')
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Выберите категорию:",
                bg='#2a1f3d', fg='#ffd6f3',
                font=('Comic Sans MS', 11)).pack(pady=15)

        cat_var = tk.StringVar(value=self.macros[macro_name].get('category', 'Все'))
        combo = ttk.Combobox(dialog, textvariable=cat_var,
                           values=self.categories,
                           state='readonly',
                           font=('Segoe UI', 10))
        combo.pack(padx=20, fill='x', ipady=5)

        def on_ok():
            new_cat = cat_var.get()
            self.macros[macro_name]['category'] = new_cat
            self.refresh_macro_list()
            self.save_macros_silent()
            dialog.destroy()

        btn = tk.Button(dialog, text="✨ OK", command=on_ok,
                       bg='#ff6ec7', fg='white',
                       font=('Comic Sans MS', 10, 'bold'),
                       relief='flat', cursor='hand2',
                       padx=20, pady=8)
        btn.pack(pady=15)

    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        self.is_recording = True
        self.current_recording = []
        self.rec_button.config(text="⏹️ Остановить Запись")
        self.status_label.config(text="⏺️ Идёт запись магии...", fg='#ff6ec7')

        def record():
            start_time = time.time()
            last_mouse_move = {'time': None, 'x': None, 'y': None}

            def on_keyboard_event(event):
                if self.is_recording:
                    self.current_recording.append({
                        'type': 'keyboard',
                        'action': event.event_type,
                        'key': event.name,
                        'time': time.time() - start_time
                    })

            def on_mouse_event(event):
                if self.is_recording:
                    if isinstance(event, mouse.ButtonEvent):
                        self.current_recording.append({
                            'type': 'mouse_click',
                            'action': event.event_type,
                            'button': event.button,
                            'x': event.x,
                            'y': event.y,
                            'time': time.time() - start_time
                        })
                    elif isinstance(event, mouse.MoveEvent):
                        current_time = time.time() - start_time
                        last_time = last_mouse_move['time']
                        last_x = last_mouse_move['x']
                        last_y = last_mouse_move['y']

                        if last_time is not None:
                            time_diff = current_time - last_time
                            distance = math.hypot(event.x - last_x, event.y - last_y)

                            if distance > 80 and time_diff > 0.06:
                                steps = max(1, min(5, int(distance / 60)))
                                for step in range(1, steps):
                                    ratio = step / steps
                                    self.current_recording.append({
                                        'type': 'mouse_move',
                                        'x': int(last_x + (event.x - last_x) * ratio),
                                        'y': int(last_y + (event.y - last_y) * ratio),
                                        'time': last_time + time_diff * ratio
                                    })

                            if time_diff < 0.01 and distance < 3:
                                return

                        self.current_recording.append({
                            'type': 'mouse_move',
                            'x': event.x,
                            'y': event.y,
                            'time': current_time
                        })
                        last_mouse_move['time'] = current_time
                        last_mouse_move['x'] = event.x
                        last_mouse_move['y'] = event.y

            keyboard.hook(on_keyboard_event)
            mouse.hook(on_mouse_event)

        self.recording_thread = threading.Thread(target=record, daemon=True)
        self.recording_thread.start()

    def stop_recording(self):
        self.is_recording = False
        keyboard.unhook_all()
        mouse.unhook_all()

        self.rec_button.config(text="🔴 Начать Запись")
        self.status_label.config(
            text=f"✅ Записано: {len(self.current_recording)} действий!",
            fg='#7ee8fa'
        )
        self.save_button.config(state='normal')

    def save_current_macro(self):
        name = self.name_entry.get().strip()
        hotkey = self.hotkey_entry.get().strip()
        category = self.new_category_var.get()

        # Remove placeholders
        if name == "Мой супер макрос":
            name = ""
        if hotkey == "ctrl+shift+1":
            hotkey = ""

        if not name:
            self.show_anime_dialog("Ой!", "Введите название макроса! 💖", "warning")
            return

        if not self.current_recording:
            self.show_anime_dialog("Упс!", "Нет записанных действий! 🌸", "warning")
            return

        self.macros[name] = {
            'actions': self.current_recording,
            'hotkey': hotkey,
            'category': category,
            'created': datetime.now().strftime('%Y-%m-%d %H:%M')
        }

        # Register hotkey
        if hotkey:
            try:
                keyboard.add_hotkey(hotkey, lambda: self.play_macro_by_name(name))
            except:
                pass

        self.refresh_macro_list()
        self.save_macros_silent()

        self.show_anime_dialog("Ура!", f"Макрос '{name}' сохранён! ✨", "success")

        # Reset
        self.current_recording = []
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, "Мой супер макрос")
        self.hotkey_entry.delete(0, tk.END)
        self.hotkey_entry.insert(0, "ctrl+shift+1")
        self.save_button.config(state='disabled')
        self.status_label.config(text="✨ Готов к магии!", fg='#c4a7e7')

    def refresh_macro_list(self):
        self.macro_tree.delete(*self.macro_tree.get_children())

        count = 0
        for name, data in self.macros.items():
            category = data.get('category', 'Все')

            # Filter by category
            if self.current_category == 'Все' or category == self.current_category:
                self.macro_tree.insert('', 'end', text=name,
                                      values=(category,
                                             data.get('hotkey', ''),
                                             len(data['actions']),
                                             data['created']))
                count += 1

        # Update count badge
        self.count_label.config(text=str(count))

    def smooth_mouse_move(self, start_x, start_y, end_x, end_y, duration=0.3, steps=20):
        """Плавное перемещение мыши с интерполяцией"""
        for i in range(steps + 1):
            t = i / steps
            # Ease in-out interpolation
            t = t * t * (3.0 - 2.0 * t)

            x = int(start_x + (end_x - start_x) * t)
            y = int(start_y + (end_y - start_y) * t)

            mouse.move(x, y, absolute=True)
            time.sleep(duration / steps)

    def play_macro(self):
        selection = self.macro_tree.selection()
        if not selection:
            self.show_anime_dialog("Внимание!",
                                  "Выберите макрос для запуска! 💫", "warning")
            return

        item = self.macro_tree.item(selection[0])
        macro_name = item['text']
        self.play_macro_by_name(macro_name)

        # Visual feedback
        self.status_label.config(text=f"▶️ Воспроизведение: {macro_name}",
                                fg='#7ee8fa')

    def play_macro_by_name(self, name):
        if name not in self.macros:
            return

        def play():
            actions = self.macros[name]['actions']
            last_time = 0
            last_x, last_y = mouse.get_position()

            for i, action in enumerate(actions):
                delay = action['time'] - last_time
                if delay > 0:
                    time.sleep(min(delay, 2))
                last_time = action['time']

                try:
                    if action['type'] == 'keyboard':
                        if action['action'] == 'down':
                            keyboard.press(action['key'])
                        elif action['action'] == 'up':
                            keyboard.release(action['key'])

                    elif action['type'] == 'mouse_click':
                        if action['action'] == 'down':
                            mouse.press(action['button'])
                        elif action['action'] == 'up':
                            mouse.release(action['button'])

                    elif action['type'] == 'mouse_move':
                        # Smooth mouse movement
                        target_x, target_y = action['x'], action['y']

                        # Calculate distance for smooth movement
                        distance = math.sqrt((target_x - last_x)**2 + (target_y - last_y)**2)

                        if distance > 50:  # Only smooth if distance is significant
                            move_duration = min(0.2, distance / 2000)  # Adaptive duration
                            steps = int(distance / 20)  # More steps for longer distances
                            steps = max(5, min(steps, 30))  # Clamp between 5-30 steps

                            self.smooth_mouse_move(last_x, last_y, target_x, target_y,
                                                 move_duration, steps)
                        else:
                            mouse.move(target_x, target_y, absolute=True)

                        last_x, last_y = target_x, target_y

                except:
                    pass

        threading.Thread(target=play, daemon=True).start()

    def delete_macro(self):
        selection = self.macro_tree.selection()
        if not selection:
            self.show_anime_dialog("Внимание!",
                                  "Выберите макрос для удаления! 🗑️", "warning")
            return

        item = self.macro_tree.item(selection[0])
        macro_name = item['text']

        # Remove hotkey
        try:
            if self.macros[macro_name].get('hotkey'):
                keyboard.remove_hotkey(self.macros[macro_name]['hotkey'])
        except:
            pass

        del self.macros[macro_name]
        self.refresh_macro_list()
        self.save_macros_silent()

        self.show_anime_dialog("Готово!", f"Макрос '{macro_name}' удалён! ✨", "success")

    def delete_all_macros(self):
        if not self.macros:
            self.show_anime_dialog("Информация",
                                  "Нет макросов для удаления! 🌸", "warning")
            return

        if self.show_anime_dialog("Внимание!",
                                 "Удалить ВСЕ макросы? Это действие нельзя отменить! 😱",
                                 "delete"):
            # Remove all hotkeys
            try:
                keyboard.unhook_all()
            except:
                pass

            self.macros.clear()
            self.refresh_macro_list()
            self.save_macros_silent()

            self.show_anime_dialog("Готово!",
                                  "Все макросы удалены! 💫", "success")

    def rename_macro(self):
        selection = self.macro_tree.selection()
        if not selection:
            return

        item = self.macro_tree.item(selection[0])
        old_name = item['text']

        # Simple dialog for new name
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ Переименовать")
        dialog.geometry("350x150")
        dialog.configure(bg='#2a1f3d')
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Новое название:",
                bg='#2a1f3d', fg='#ffd6f3',
                font=('Comic Sans MS', 11)).pack(pady=15)

        entry = tk.Entry(dialog, bg='#3e2f5b', fg='#ffd6f3',
                        font=('Segoe UI', 11), relief='flat',
                        insertbackground='#ff6ec7')
        entry.pack(padx=20, fill='x', ipady=5)
        entry.insert(0, old_name)
        entry.select_range(0, tk.END)

        def on_ok():
            new_name = entry.get().strip()
            if new_name and new_name != old_name:
                self.macros[new_name] = self.macros.pop(old_name)
                self.refresh_macro_list()
                self.save_macros_silent()
            dialog.destroy()

        btn = tk.Button(dialog, text="✨ OK", command=on_ok,
                       bg='#ff6ec7', fg='white',
                       font=('Comic Sans MS', 10, 'bold'),
                       relief='flat', cursor='hand2',
                       padx=20, pady=8)
        btn.pack(pady=15)

        entry.focus()
        entry.bind('<Return>', lambda e: on_ok())

    def show_context_menu(self, event):
        try:
            self.macro_tree.selection_set(
                self.macro_tree.identify_row(event.y)
            )
            self.context_menu.post(event.x_root, event.y_root)
        except:
            pass

    def save_macros_silent(self):
        try:
            data = {
                'categories': self.categories,
                'macros': self.macros
            }
            with open('macros.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass

    def load_macros(self):
        try:
            with open('macros.json', 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Load categories
            if 'categories' in data:
                self.categories = data['categories']
                self.new_category_combo['values'] = self.categories

            # Load macros
            if 'macros' in data:
                self.macros = data['macros']
            else:
                # Old format compatibility
                self.macros = data

            # Register hotkeys
            for name, macro_data in self.macros.items():
                if macro_data.get('hotkey'):
                    try:
                        keyboard.add_hotkey(macro_data['hotkey'],
                                          lambda n=name: self.play_macro_by_name(n))
                    except:
                        pass

            self.refresh_macro_list()
        except FileNotFoundError:
            pass
        except:
            pass

    def load_macros_file(self):
        filename = filedialog.askopenfilename(
            title="Выбрать файл макросов 📂",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Load categories
                if 'categories' in data:
                    self.categories = data['categories']
                    self.new_category_combo['values'] = self.categories

                # Load macros
                if 'macros' in data:
                    self.macros = data['macros']
                else:
                    self.macros = data

                keyboard.unhook_all()
                for name, macro_data in self.macros.items():
                    if macro_data.get('hotkey'):
                        try:
                            keyboard.add_hotkey(macro_data['hotkey'],
                                              lambda n=name: self.play_macro_by_name(n))
                        except:
                            pass

                self.refresh_macro_list()
                self.show_anime_dialog("Успех!",
                                      "Макросы загружены! 📂✨", "success")
            except Exception as e:
                self.show_anime_dialog("Ошибка!",
                                      f"Не удалось загрузить: {str(e)} 😢", "error")

    def export_macros(self):
        if not self.macros:
            self.show_anime_dialog("Внимание!",
                                  "Нет макросов для экспорта! 🌸", "warning")
            return

        filename = filedialog.asksaveasfilename(
            title="Экспорт макросов 📤",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if filename:
            try:
                data = {
                    'categories': self.categories,
                    'macros': self.macros
                }
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                self.show_anime_dialog("Успех!",
                                      "Макросы экспортированы! 📤✨", "success")
            except Exception as e:
                self.show_anime_dialog("Ошибка!",
                                      f"Не удалось экспортировать: {str(e)} 😢",
                                      "error")

    def on_macro_double_click(self, event):
        self.play_macro()


def main():
    root = tk.Tk()
    app = MacroManager(root)

    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')

    root.mainloop()


if __name__ == "__main__":
    main()
