from customtkinter import *
from tkinter import filedialog
from tkinterdnd2 import DND_FILES, TkinterDnD
import os, math, sys, subprocess
import threading
import queue
from system import Convertation
from setting import ALL_FORMATS

class Tk(CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

conversion_queue = queue.Queue()

BG_COLOR = '#1b0000'
FG_COLOR = '#360000'
HOVER_COLOR = '#4d0000'
BORDER_COLOR = '#ff0000'
NAME_APP = 'Name APP'
PATH_ICON = ''
count_selected_files = 0

all_files = []
to_path = None

filters = {}
for FORMAT, exts in ALL_FORMATS.items():
    filters[FORMAT] = (FORMAT, f"*.{' *.'.join(exts)}")

def format_size(size_bytes: int) -> str:
    for unit in ("Б", "КБ", "МБ", "ГБ", "ТБ"):
        if size_bytes < 1024:
            return f"{math.ceil(size_bytes)} {unit}"
        size_bytes /= 1024
    return f"{math.ceil(size_bytes)} ПБ"

def open_file(path: str) -> None:
    try:
        if os.name == 'nt':
            os.startfile(path)
        elif sys.platform == 'darwin':
            subprocess.Popen(['open', path])
        else:
            subprocess.Popen(['xdg-open', path])
    except Exception as e:
        print(f"Не удалось открыть файл: {e}")

def add_file(path: str) -> None:
    global count_selected_files, all_files

    filename = os.path.basename(path)
    if '.' in filename:
        name, ext = filename.rsplit('.', 1)
    else:
        name, ext = filename, ''

    display_name = name[:20].strip()
    if len(name) > 20:
        display_name += '...'

    try:
        size = os.path.getsize(path)
    except OSError:
        size = 0

    frame_file = CTkFrame(
        selected_files_frame,
        height=40,
        bg_color=FG_COLOR,
        fg_color=FG_COLOR,
        border_color=BORDER_COLOR,
        border_width=1,
        corner_radius=8
    )
    frame_file.pack(pady=(5, 5), fill='x', padx=5)
    frame_file.pack_propagate(False)

    full_display = display_name + ('.' + ext if ext else '') + f' ({format_size(size)})'

    CTkButton(
        frame_file,
        font=('Arial', 12, 'bold'),
        text=full_display,
        bg_color='transparent',
        text_color='#ffffff',
        fg_color='transparent',
        hover_color=FG_COLOR,
        cursor='hand2',
        command=lambda p=path: open_file(p)
    ).pack(side='left', padx=(5, 0))

    def delete_file():
        global count_selected_files, all_files
        frame_file.destroy()

        all_files = [file for file in all_files if file != path]

        count_selected_files -= 1
        selected_files_text.configure(text=f'Selected files ({count_selected_files})')
        update_format_state()

    CTkButton(
        frame_file,
        width=30,
        height=30,
        text='x',
        font=('Arial', 16, 'bold'),
        border_width=1,
        border_color=BORDER_COLOR,
        hover_color=HOVER_COLOR,
        fg_color=FG_COLOR,
        bg_color=FG_COLOR,
        cursor='hand2',
        corner_radius=8,
        command=delete_file
    ).pack(side='right', padx=(0, 5))

    all_files.append(path)
    count_selected_files += 1
    selected_files_text.configure(text=f'Selected files ({count_selected_files})')
    update_format_state()

def update_format_state() -> None:
    if count_selected_files > 0:
        current = before_format.get()
        after_format.configure(
            state='normal',
            values=ALL_FORMATS.get(current, [])
        )
        before_format.configure(state='disabled')
    else:
        after_format.configure(state='disabled', values=['None'])
        before_format.configure(state='normal')

def select_files(types: str = 'images') -> None:
    selected_filter = filters.get(types, filters['images'])

    file_paths = filedialog.askopenfilenames(
        title=f"Выберите файлы ({selected_filter[0].lower()})",
        filetypes=(selected_filter,)
    )

    if file_paths:
        for f in file_paths:
            add_file(f)

def drop_files(event) -> None:
    file_paths = window.tk.splitlist(event.data)
    allowed_exts = ALL_FORMATS.get(before_format.get(), [])

    for f in file_paths:
        f = f.replace('\\', '/')
        if '.' in f and f.rsplit('.', 1)[-1].lower() in allowed_exts:
            add_file(f)

def clear_selected_files() -> None:
    global count_selected_files, all_files, to_path
    for child in selected_files_frame.winfo_children():
        child.destroy()
    selected_files_frame.update_idletasks()
    selected_files_frame._parent_canvas.configure(scrollregion=(0, 0, 0, 0))
    selected_files_frame._parent_canvas.yview_moveto(0.0)

    count_selected_files = 0
    all_files = []
    selected_files_text.configure(text=f'Selected files ({count_selected_files})')
    update_format_state()

def select_folder() -> None:
    global to_path
    folder_path = filedialog.askdirectory(title="Выберите папку", initialdir="C:/")
    if folder_path:
        to_path = folder_path
        path_button.configure(text='Path (Selected)', border_color='#00bb25')
    else:
        to_path = None
        path_button.configure(text='Path (None)', border_color=BORDER_COLOR)

def show_result(message: str, has_errors: bool = False) -> None:
    top = CTkToplevel(window)
    top.title('Результат')
    top.geometry('360x240')
    top.configure(fg_color=BG_COLOR)
    top.resizable(False, False)
    top.grab_set()

    CTkLabel(
        top,
        text='Конвертация завершена' if not has_errors else 'Завершено с ошибками',
        font=('Arial', 14, 'bold'),
        text_color='#00bb25' if not has_errors else '#ff5555',
        bg_color=BG_COLOR,
    ).pack(pady=(15, 5))

    textbox = CTkTextbox(
        top,
        width=320,
        height=130,
        fg_color=FG_COLOR,
        text_color='#ffffff',
        border_width=1,
        border_color=BORDER_COLOR,
        corner_radius=8,
        font=('Arial', 11),
    )
    textbox.pack(padx=15, pady=5)
    textbox.insert('1.0', message)
    textbox.configure(state='disabled')

    CTkButton(
        top,
        text='OK',
        width=100,
        height=32,
        fg_color=FG_COLOR,
        hover_color=HOVER_COLOR,
        border_width=1,
        border_color=BORDER_COLOR,
        text_color='#ffffff',
        font=('Arial', 12, 'bold'),
        command=top.destroy,
    ).pack(pady=(5, 10))

def convert() -> None:
    global to_path

    if to_path is None:
        show_result('Сначала выберите папку назначения (Path).', True)
        return

    if not all_files:
        show_result('Сначала добавьте файлы.', True)
        return

    target_ext = after_format.get()

    if not target_ext or target_ext == 'None':
        show_result('Выберите целевой формат (to).', True)
        return

    files = list(all_files)
    output_dir = to_path

    ready_button.configure(
        state='disabled',
        text='Converting...'
    )

    def worker():
        success = []
        errors = []

        total = len(files)

        for i, path in enumerate(files, 1):
            conversion_queue.put(('progress', i, total))

            try:
                conv = Convertation(path, output_dir=output_dir)
                new_path = conv.convert_to(target_ext)
                success.append(new_path)

            except Exception as e:
                errors.append((os.path.basename(path), str(e)))

        conversion_queue.put(('done', success, errors, total))

    threading.Thread(
        target=worker,
        daemon=True
    ).start()

    window.after(100, check_conversion_queue)

def check_conversion_queue() -> None:
    try:
        while True:
            message = conversion_queue.get_nowait()

            if message[0] == 'progress':
                _, current, total = message

                ready_button.configure(
                    text=f'Converting {current}/{total}...'
                )

            elif message[0] == 'done':
                _, success, errors, total = message

                ready_button.configure(
                    state='normal',
                    text='Convert'
                )

                msg = f"Успешно: {len(success)} / {total}"

                if errors:
                    msg += f"\nОшибок: {len(errors)}"

                    details = "\n".join(
                        f"• {name}: {err}"
                        for name, err in errors[:10]
                    )

                    if len(errors) > 10:
                        details += f"\n… и ещё {len(errors) - 10}"

                    msg += "\n\n" + details

                show_result(msg, has_errors=bool(errors))

                clear_selected_files()
                after_format.set('None')

                before_format.configure(state='normal')

                after_format.configure(
                    state='disabled',
                    values=['None']
                )

                return

    except queue.Empty:
        pass

    window.after(100, check_conversion_queue)

# Настройка главного окна
window = Tk()
window.title(NAME_APP)
window.config(background=BG_COLOR)
window.geometry('400x530')
window.resizable(False, False)

if PATH_ICON:
    try:
        window.iconbitmap(PATH_ICON)
    except Exception:
        pass

# Заголовок
header_frame = CTkFrame(
    window,
    height=40,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    corner_radius=0,
    border_width=1,
    border_color=BORDER_COLOR
)
header_frame.pack(fill='x')
header_frame.pack_propagate(False)

CTkLabel(
    header_frame,
    font=('Arial', 14, 'bold'),
    text=NAME_APP,
    bg_color=FG_COLOR,
    text_color='#ffffff'
).pack(padx=(5, 0), anchor='w', expand=True)

# Виджеты выбора файлов
selected_files_text = CTkLabel(
    window,
    font=('Arial', 18, 'bold'),
    text='Selected files (0)',
    bg_color=BG_COLOR,
    text_color='#ffffff'
)
selected_files_text.pack(pady=(10, 1))

selected_files_frame = CTkScrollableFrame(
    window,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    corner_radius=10,
    border_width=1,
    border_color=BORDER_COLOR,
    scrollbar_button_color=HOVER_COLOR,
    scrollbar_button_hover_color=HOVER_COLOR,
    height=120,
)
selected_files_frame.pack(fill='x', padx=35, pady=(0, 10))
selected_files_frame._parent_canvas.drop_target_register(DND_FILES)
selected_files_frame._parent_canvas.dnd_bind('<<Drop>>', drop_files)

controls_frame = CTkFrame(
    window,
    bg_color=BG_COLOR,
    fg_color=BG_COLOR,
    corner_radius=0,
)
controls_frame.pack(fill='x', padx=35, pady=(0, 10))

select_files_button = CTkButton(
    controls_frame,
    width=100,
    height=40,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    text='Select',
    text_color='#ffffff',
    border_width=1,
    border_color=BORDER_COLOR,
    hover_color=HOVER_COLOR,
    cursor="hand2",
    font=('Arial', 14, 'bold'),
    command=lambda: select_files(before_format.get())
)
select_files_button.pack(side='left', expand=True)

before_format = CTkOptionMenu(
    controls_frame,
    width=100,
    height=40,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    dropdown_fg_color=FG_COLOR,
    dropdown_hover_color=HOVER_COLOR,
    button_color=HOVER_COLOR,
    button_hover_color=FG_COLOR,
    values=list(ALL_FORMATS),
)
before_format.pack(side='left', expand=True)

clear_select_files_button = CTkButton(
    controls_frame,
    width=100,
    height=40,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    text='Clear',
    text_color='#ffffff',
    border_width=1,
    border_color=BORDER_COLOR,
    hover_color=HOVER_COLOR,
    cursor="hand2",
    font=('Arial', 14, 'bold'),
    command=clear_selected_files
)
clear_select_files_button.pack(side='left', expand=True)

controls_frame2 = CTkFrame(
    window,
    bg_color=BG_COLOR,
    fg_color=BG_COLOR,
    corner_radius=0,
)
controls_frame2.pack(fill='x', padx=35, pady=(0, 10))

CTkLabel(
    controls_frame2,
    font=('Arial', 18, 'bold'),
    text='to',
    bg_color=BG_COLOR,
    text_color='#ffffff'
).pack(side='left', padx=(100, 0))

after_format = CTkOptionMenu(
    controls_frame2,
    width=120,
    height=40,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    dropdown_fg_color=FG_COLOR,
    dropdown_hover_color=HOVER_COLOR,
    button_color=HOVER_COLOR,
    button_hover_color=FG_COLOR,
    values=['None'],
    state='disabled'
)
after_format.pack(side='left', padx=(13, 0))

path_button = CTkButton(
    window,
    width=180,
    height=40,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    text='Path (None)',
    text_color='#ffffff',
    border_width=1,
    border_color=BORDER_COLOR,
    hover_color=HOVER_COLOR,
    cursor="hand2",
    font=('Arial', 14, 'bold'),
    command=select_folder
)
path_button.pack(pady=(1, 5))

ready_button = CTkButton(
    window,
    width=160,
    height=50,
    bg_color=BG_COLOR,
    fg_color=FG_COLOR,
    text='Convert',
    text_color='#ffffff',
    border_width=1,
    border_color=BORDER_COLOR,
    hover_color=HOVER_COLOR,
    cursor="hand2",
    font=('Arial', 14, 'bold'),
    command=convert
)
ready_button.pack(pady=(5, 0))

if __name__ == '__main__':
    window.mainloop()