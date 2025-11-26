import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import keyboard
import mouse
import threading
import time
from datetime import datetime


class MacroManager:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ Macro Manager Pro")
        self.root.geometry("900x650")
        self.root.configure(bg='#1e1e2e')

        self.macros = {}
        self.is_recording = False
        self.current_recording = []
        self.recording_thread = None

        self.setup_styles()
        self.create_ui()
        self.load_macros()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        # Configure colors
        bg_color = '#1e1e2e'
        fg_color = '#cdd6f4'
        accent_color = '#89b4fa'
        surface_color = '#313244'

        style.configure('Title.TLabel',
                       background=bg_color,
                       foreground=accent_color,
                       font=('Segoe UI', 24, 'bold'))

        style.configure('Subtitle.TLabel',
                       background=bg_color,
                       foreground=fg_color,
                       font=('Segoe UI', 10))

        style.configure('Card.TFrame',
                       background=surface_color,
                       borderwidth=0)

        style.configure('Treeview',
                       background=surface_color,
                       foreground=fg_color,
                       fieldbackground=surface_color,
                       borderwidth=0,
                       font=('Segoe UI', 10))

        style.configure('Treeview.Heading',
                       background='#45475a',
                       foreground=fg_color,
                       font=('Segoe UI', 10, 'bold'))

        style.map('Treeview', background=[('selected', accent_color)])

    def create_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg='#1e1e2e', pady=20)
        header_frame.pack(fill='x', padx=30)

        title_label = ttk.Label(header_frame, text="⚡ Macro Manager", style='Title.TLabel')
        title_label.pack(anchor='w')

        subtitle_label = ttk.Label(header_frame,
                                   text="Автоматизируйте ваши действия с помощью макросов",
                                   style='Subtitle.TLabel')
        subtitle_label.pack(anchor='w', pady=(5, 0))

        # Main container
        main_container = tk.Frame(self.root, bg='#1e1e2e')
        main_container.pack(fill='both', expand=True, padx=30, pady=(0, 30))

        # Left panel - Macro list
        left_panel = self.create_left_panel(main_container)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 15))

        # Right panel - Controls
        right_panel = self.create_right_panel(main_container)
        right_panel.pack(side='right', fill='y')

    def create_left_panel(self, parent):
        frame = tk.Frame(parent, bg='#313244', relief='flat', bd=0)

        # Header
        header = tk.Frame(frame, bg='#313244', pady=15, padx=20)
        header.pack(fill='x')

        header_label = tk.Label(header, text="📋 Список макросов",
                               bg='#313244', fg='#cdd6f4',
                               font=('Segoe UI', 12, 'bold'))
        header_label.pack(side='left')

        # Treeview
        tree_frame = tk.Frame(frame, bg='#313244')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))

        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side='right', fill='y')

        self.macro_tree = ttk.Treeview(tree_frame,
                                       columns=('hotkey', 'actions', 'created'),
                                       show='tree headings',
                                       yscrollcommand=scrollbar.set,
                                       selectmode='browse')

        self.macro_tree.heading('#0', text='Название')
        self.macro_tree.heading('hotkey', text='Горячая клавиша')
        self.macro_tree.heading('actions', text='Действия')
        self.macro_tree.heading('created', text='Создан')

        self.macro_tree.column('#0', width=200)
        self.macro_tree.column('hotkey', width=150)
        self.macro_tree.column('actions', width=100)
        self.macro_tree.column('created', width=150)

        self.macro_tree.pack(fill='both', expand=True)
        scrollbar.config(command=self.macro_tree.yview)

        self.macro_tree.bind('<Double-Button-1>', self.on_macro_double_click)

        return frame

    def create_right_panel(self, parent):
        frame = tk.Frame(parent, bg='#313244', width=280)

        # Recording section
        rec_section = self.create_section(frame, "🔴 Запись макроса")
        rec_section.pack(fill='x', pady=(0, 15))

        self.rec_button = self.create_button(rec_section, "Начать запись",
                                             self.toggle_recording, '#a6e3a1')
        self.rec_button.pack(pady=10, padx=20, fill='x')

        self.status_label = tk.Label(rec_section, text="Готов к записи",
                                    bg='#313244', fg='#cdd6f4',
                                    font=('Segoe UI', 9))
        self.status_label.pack(pady=(0, 10))

        # Macro name input
        name_frame = tk.Frame(rec_section, bg='#313244')
        name_frame.pack(fill='x', padx=20, pady=(0, 10))

        tk.Label(name_frame, text="Название:", bg='#313244',
                fg='#cdd6f4', font=('Segoe UI', 9)).pack(anchor='w')

        self.name_entry = tk.Entry(name_frame, bg='#45475a', fg='#cdd6f4',
                                   font=('Segoe UI', 10), relief='flat',
                                   insertbackground='#cdd6f4')
        self.name_entry.pack(fill='x', pady=(5, 0), ipady=5)

        # Hotkey input
        hotkey_frame = tk.Frame(rec_section, bg='#313244')
        hotkey_frame.pack(fill='x', padx=20, pady=(0, 10))

        tk.Label(hotkey_frame, text="Горячая клавиша:", bg='#313244',
                fg='#cdd6f4', font=('Segoe UI', 9)).pack(anchor='w')

        self.hotkey_entry = tk.Entry(hotkey_frame, bg='#45475a', fg='#cdd6f4',
                                     font=('Segoe UI', 10), relief='flat',
                                     insertbackground='#cdd6f4')
        self.hotkey_entry.pack(fill='x', pady=(5, 0), ipady=5)
        self.hotkey_entry.insert(0, "ctrl+shift+1")

        # Save button
        self.save_button = self.create_button(rec_section, "💾 Сохранить макрос",
                                              self.save_current_macro, '#89b4fa')
        self.save_button.pack(pady=10, padx=20, fill='x')
        self.save_button.config(state='disabled')

        # Separator
        tk.Frame(frame, bg='#45475a', height=2).pack(fill='x', pady=15)

        # Control section
        control_section = self.create_section(frame, "⚙️ Управление")
        control_section.pack(fill='x', pady=(0, 15))

        self.create_button(control_section, "▶️ Запустить",
                          self.play_macro, '#a6e3a1').pack(pady=5, padx=20, fill='x')

        self.create_button(control_section, "🗑️ Удалить",
                          self.delete_macro, '#f38ba8').pack(pady=5, padx=20, fill='x')

        # Separator
        tk.Frame(frame, bg='#45475a', height=2).pack(fill='x', pady=15)

        # File operations
        file_section = self.create_section(frame, "📁 Файл")
        file_section.pack(fill='x')

        self.create_button(file_section, "💾 Сохранить все",
                          self.save_macros, '#89b4fa').pack(pady=5, padx=20, fill='x')

        self.create_button(file_section, "📂 Загрузить",
                          self.load_macros_file, '#89b4fa').pack(pady=5, padx=20, fill='x')

        return frame

    def create_section(self, parent, title):
        section = tk.Frame(parent, bg='#313244')

        title_label = tk.Label(section, text=title, bg='#313244',
                              fg='#cdd6f4', font=('Segoe UI', 11, 'bold'))
        title_label.pack(anchor='w', padx=20, pady=(15, 5))

        return section

    def create_button(self, parent, text, command, color='#89b4fa'):
        button = tk.Button(parent, text=text, command=command,
                          bg=color, fg='#1e1e2e',
                          font=('Segoe UI', 10, 'bold'),
                          relief='flat', cursor='hand2',
                          activebackground=color,
                          activeforeground='#1e1e2e',
                          padx=20, pady=8)

        # Hover effects
        def on_enter(e):
            button['bg'] = self.lighten_color(color)

        def on_leave(e):
            button['bg'] = color

        button.bind('<Enter>', on_enter)
        button.bind('<Leave>', on_leave)

        return button

    def lighten_color(self, color):
        # Simple color lightening
        colors = {
            '#89b4fa': '#a5c7ff',
            '#a6e3a1': '#bdf0b8',
            '#f38ba8': '#ff9fb5'
        }
        return colors.get(color, color)

    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        self.is_recording = True
        self.current_recording = []
        self.rec_button.config(text="⏹️ Остановить запись", bg='#f38ba8')
        self.status_label.config(text="⏺️ Идёт запись...", fg='#f38ba8')

        def record():
            start_time = time.time()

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
                        # Record only significant moves to reduce noise
                        if len(self.current_recording) == 0 or \
                           self.current_recording[-1]['type'] != 'mouse_move' or \
                           time.time() - start_time - self.current_recording[-1]['time'] > 0.1:
                            self.current_recording.append({
                                'type': 'mouse_move',
                                'x': event.x,
                                'y': event.y,
                                'time': time.time() - start_time
                            })

            keyboard.hook(on_keyboard_event)
            mouse.hook(on_mouse_event)

        self.recording_thread = threading.Thread(target=record, daemon=True)
        self.recording_thread.start()

    def stop_recording(self):
        self.is_recording = False
        keyboard.unhook_all()
        mouse.unhook_all()

        self.rec_button.config(text="Начать запись", bg='#a6e3a1')
        self.status_label.config(text=f"✅ Записано действий: {len(self.current_recording)}",
                                fg='#a6e3a1')
        self.save_button.config(state='normal')

    def save_current_macro(self):
        name = self.name_entry.get().strip()
        hotkey = self.hotkey_entry.get().strip()

        if not name:
            messagebox.showwarning("Предупреждение", "Введите название макроса!")
            return

        if not self.current_recording:
            messagebox.showwarning("Предупреждение", "Нет записанных действий!")
            return

        self.macros[name] = {
            'actions': self.current_recording,
            'hotkey': hotkey,
            'created': datetime.now().strftime('%Y-%m-%d %H:%M')
        }

        # Register hotkey
        try:
            keyboard.add_hotkey(hotkey, lambda: self.play_macro_by_name(name))
        except:
            pass

        self.refresh_macro_list()
        self.save_macros()

        messagebox.showinfo("Успех", f"Макрос '{name}' сохранён!")

        # Reset
        self.current_recording = []
        self.name_entry.delete(0, tk.END)
        self.save_button.config(state='disabled')
        self.status_label.config(text="Готов к записи", fg='#cdd6f4')

    def refresh_macro_list(self):
        self.macro_tree.delete(*self.macro_tree.get_children())

        for name, data in self.macros.items():
            self.macro_tree.insert('', 'end', text=name,
                                  values=(data['hotkey'],
                                         len(data['actions']),
                                         data['created']))

    def play_macro(self):
        selection = self.macro_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите макрос для воспроизведения!")
            return

        item = self.macro_tree.item(selection[0])
        macro_name = item['text']
        self.play_macro_by_name(macro_name)

    def play_macro_by_name(self, name):
        if name not in self.macros:
            return

        def play():
            actions = self.macros[name]['actions']
            last_time = 0

            for action in actions:
                # Wait for the time delay
                delay = action['time'] - last_time
                if delay > 0:
                    time.sleep(min(delay, 2))  # Cap delays at 2 seconds
                last_time = action['time']

                # Execute action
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
                        mouse.move(action['x'], action['y'], absolute=True)
                except:
                    pass

        threading.Thread(target=play, daemon=True).start()

    def delete_macro(self):
        selection = self.macro_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите макрос для удаления!")
            return

        item = self.macro_tree.item(selection[0])
        macro_name = item['text']

        if messagebox.askyesno("Подтверждение", f"Удалить макрос '{macro_name}'?"):
            # Remove hotkey
            try:
                keyboard.remove_hotkey(self.macros[macro_name]['hotkey'])
            except:
                pass

            del self.macros[macro_name]
            self.refresh_macro_list()
            self.save_macros()
            messagebox.showinfo("Успех", "Макрос удалён!")

    def save_macros(self):
        try:
            with open('macros.json', 'w', encoding='utf-8') as f:
                json.dump(self.macros, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Успех", "Макросы сохранены!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {str(e)}")

    def load_macros(self):
        try:
            with open('macros.json', 'r', encoding='utf-8') as f:
                self.macros = json.load(f)

            # Register hotkeys
            for name, data in self.macros.items():
                try:
                    keyboard.add_hotkey(data['hotkey'],
                                      lambda n=name: self.play_macro_by_name(n))
                except:
                    pass

            self.refresh_macro_list()
        except FileNotFoundError:
            pass
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить: {str(e)}")

    def load_macros_file(self):
        filename = filedialog.askopenfilename(
            title="Выбрать файл макросов",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.macros = json.load(f)

                # Register hotkeys
                keyboard.unhook_all()
                for name, data in self.macros.items():
                    try:
                        keyboard.add_hotkey(data['hotkey'],
                                          lambda n=name: self.play_macro_by_name(n))
                    except:
                        pass

                self.refresh_macro_list()
                messagebox.showinfo("Успех", "Макросы загружены!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить: {str(e)}")

    def on_macro_double_click(self, event):
        self.play_macro()


def main():
    root = tk.Tk()
    app = MacroManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
