import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary - Дневник погоды")
        self.root.geometry("850x650")
        self.root.resizable(True, True)
        
        # Файл для избранного (сохранённые записи)
        self.favorites_file = "favorites_weather.json"
        self.favorites = self.load_favorites()
        
        # Хранилище всех записей (обычно загружается из файла, здесь для примера добавим несколько)
        self.weather_records = []   # список словарей с полями: date, temp, weather_type, humidity, wind, notes
        self.load_sample_data()     # загружаем пример данных или можно загружать из отдельного JSON
        
        # Создание интерфейса
        self.create_widgets()
        
        # Привязка клавиши Enter к поиску
        self.search_entry.bind("<Return>", lambda event: self.search_records())
    
    def load_sample_data(self):
        """Загрузка демо-данных (в реальном проекте можно читать weather_data.json)"""
        if os.path.exists("weather_data.json"):
            try:
                with open("weather_data.json", "r", encoding="utf-8") as f:
                    self.weather_records = json.load(f)
            except:
                self.weather_records = []
        else:
            # Демо-записи
            self.weather_records = [
                {"date": "2025-05-01", "temp": "+22°C", "weather_type": "Солнечно", "humidity": "45%", "wind": "2 м/с", "notes": "Отличный день"},
                {"date": "2025-05-02", "temp": "+18°C", "weather_type": "Облачно", "humidity": "60%", "wind": "4 м/с", "notes": "Прохладно"},
                {"date": "2025-05-03", "temp": "+10°C", "weather_type": "Дождь", "humidity": "85%", "wind": "5 м/с", "notes": "Зонт обязателен"},
                {"date": "2025-05-04", "temp": "+15°C", "weather_type": "Туман", "humidity": "90%", "wind": "1 м/с", "notes": "Плохая видимость"},
                {"date": "2025-05-05", "temp": "+25°C", "weather_type": "Солнечно", "humidity": "40%", "wind": "3 м/с", "notes": "Жарко"},
            ]
            self.save_weather_data()
    
    def save_weather_data(self):
        """Сохранить все записи погоды в JSON"""
        with open("weather_data.json", "w", encoding="utf-8") as f:
            json.dump(self.weather_records, f, ensure_ascii=False, indent=2)
    
    def create_widgets(self):
        # Верхняя панель с поиском
        search_frame = ttk.Frame(self.root, padding="10")
        search_frame.pack(fill=tk.X)
        
        ttk.Label(search_frame, text="Поиск по дате (ГГГГ-ММ-ДД) или по типу погоды:").pack(side=tk.LEFT)
        
        self.search_entry = ttk.Entry(search_frame, width=30, font=("Arial", 12))
        self.search_entry.pack(side=tk.LEFT, padx=(10, 10), fill=tk.X, expand=True)
        
        self.search_btn = ttk.Button(search_frame, text="🔍 Найти", command=self.search_records)
        self.search_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.favorites_btn = ttk.Button(search_frame, text="⭐ Избранное", command=self.show_favorites)
        self.favorites_btn.pack(side=tk.LEFT)
        
        # Кнопка добавления новой записи
        self.add_btn = ttk.Button(search_frame, text="➕ Новая запись", command=self.add_new_record)
        self.add_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # Основная область (два списка)
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Результаты поиска (левая панель)
        left_frame = ttk.LabelFrame(main_frame, text="Результаты поиска", padding="5")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.results_listbox = tk.Listbox(left_frame, height=20, font=("Arial", 10))
        self.results_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        results_scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.results_listbox.yview)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_listbox.config(yscrollcommand=results_scrollbar.set)
        
        results_btn_frame = ttk.Frame(left_frame)
        results_btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Button(results_btn_frame, text="➕ Добавить в избранное", 
                  command=self.add_to_favorites_from_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(results_btn_frame, text="📋 Просмотреть детали", 
                  command=self.view_details_from_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(results_btn_frame, text="✏️ Редактировать", 
                  command=self.edit_record_from_results).pack(side=tk.LEFT, padx=5)
        
        # Избранные записи (правая панель)
        right_frame = ttk.LabelFrame(main_frame, text="⭐ Избранные записи", padding="5")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.favorites_listbox = tk.Listbox(right_frame, height=20, font=("Arial", 10))
        self.favorites_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        fav_scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.favorites_listbox.yview)
        fav_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.favorites_listbox.config(yscrollcommand=fav_scrollbar.set)
        
        fav_btn_frame = ttk.Frame(right_frame)
        fav_btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Button(fav_btn_frame, text="❌ Удалить из избранного", 
                  command=self.remove_from_favorites).pack(side=tk.LEFT, padx=5)
        ttk.Button(fav_btn_frame, text="📋 Просмотреть детали", 
                  command=self.view_details_from_favorites).pack(side=tk.LEFT, padx=5)
        
        # Статус-бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе. Всего записей: " + str(len(self.weather_records)))
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_favorites(self):
        """Загрузка избранных записей из JSON"""
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_favorites(self):
        """Сохранение избранных записей в JSON"""
        with open(self.favorites_file, 'w', encoding='utf-8') as f:
            json.dump(self.favorites, f, ensure_ascii=False, indent=2)
        self.update_favorites_display()
    
    def update_favorites_display(self):
        """Обновление отображения списка избранных"""
        self.favorites_listbox.delete(0, tk.END)
        for idx, data in self.favorites.items():
            display_text = f"{data.get('date', 'Нет даты')} - {data.get('weather_type', '')} {data.get('temp', '')}"
            self.favorites_listbox.insert(tk.END, display_text)
    
    def search_records(self):
        """Поиск записей по дате или типу погоды"""
        query = self.search_entry.get().strip().lower()
        
        if not query:
            # Если пустой поиск - показать все записи
            results = self.weather_records
            self.status_var.set("Показаны все записи")
        else:
            results = []
            for rec in self.weather_records:
                if query in rec['date'].lower() or query in rec['weather_type'].lower():
                    results.append(rec)
            self.status_var.set(f"Найдено записей: {len(results)}")
        
        self.results_listbox.delete(0, tk.END)
        self.last_results = results   # сохраняем для дальнейшего использования
        
        if results:
            for rec in results:
                display_text = f"{rec['date']} - {rec['weather_type']}, {rec['temp']} (влажн.{rec['humidity']})"
                self.results_listbox.insert(tk.END, display_text)
        else:
            self.results_listbox.insert(tk.END, "Записи не найдены")
    
    def get_selected_record_from_results(self):
        """Получение выбранной записи из результатов поиска"""
        selection = self.results_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите запись из результатов поиска")
            return None
        
        idx = selection[0]
        if not hasattr(self, 'last_results') or idx >= len(self.last_results):
            return None
        
        return self.last_results[idx]
    
    def add_to_favorites_from_results(self):
        """Добавить выбранную запись в избранное"""
        record = self.get_selected_record_from_results()
        if not record:
            return
        
        # Используем комбинацию даты и типа погоды как ключ (можно и индекс, но для простоты - дата+время)
        key = f"{record['date']}_{record['weather_type']}"
        if key in self.favorites:
            messagebox.showinfo("Информация", "Эта запись уже в избранном")
            return
        
        self.favorites[key] = record.copy()
        self.save_favorites()
        self.status_var.set(f"Запись от {record['date']} добавлена в избранное")
        messagebox.showinfo("Успех", "Запись добавлена в избранное")
    
    def remove_from_favorites(self):
        """Удалить выбранную запись из избранного"""
        selection = self.favorites_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите запись в избранном")
            return
        
        selected_text = self.favorites_listbox.get(selection[0])
        # Ищем ключ по тексту
        for key, data in self.favorites.items():
            display_test = f"{data.get('date')} - {data.get('weather_type')} {data.get('temp')}"
            if display_test == selected_text:
                if messagebox.askyesno("Подтверждение", f"Удалить запись {selected_text} из избранного?"):
                    del self.favorites[key]
                    self.save_favorites()
                    self.status_var.set("Запись удалена из избранного")
                return
    
    def view_details_from_results(self):
        record = self.get_selected_record_from_results()
        if record:
            self.show_record_details(record)
    
    def view_details_from_favorites(self):
        selection = self.favorites_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите запись в избранном")
            return
        selected_text = self.favorites_listbox.get(selection[0])
        for data in self.favorites.values():
            if f"{data.get('date')} - {data.get('weather_type')} {data.get('temp')}" == selected_text:
                self.show_record_details(data)
                return
    
    def show_record_details(self, record):
        """Окно с детальной информацией о погоде"""
        win = tk.Toplevel(self.root)
        win.title(f"Детали погоды - {record['date']}")
        win.geometry("450x400")
        
        text_widget = tk.Text(win, wrap=tk.WORD, font=("Arial", 10), padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        details = f"""
╔════════════════════════════════════════════╗
║           ДНЕВНИК ПОГОДЫ                   ║
╚════════════════════════════════════════════╝

📅 Дата: {record['date']}
🌡️ Температура: {record['temp']}
☁️ Тип погоды: {record['weather_type']}
💧 Влажность: {record['humidity']}
🌬️ Ветер: {record['wind']}
📝 Заметки: {record.get('notes', 'Нет')}
        """
        text_widget.insert(tk.END, details)
        text_widget.config(state=tk.DISABLED)
        ttk.Button(win, text="Закрыть", command=win.destroy).pack(pady=10)
    
    def add_new_record(self):
        """Окно для добавления новой записи о погоде"""
        win = tk.Toplevel(self.root)
        win.title("Новая запись о погоде")
        win.geometry("400x450")
        win.grab_set()
        
        ttk.Label(win, text="Дата (ГГГГ-ММ-ДД):").pack(pady=(10,0))
        date_entry = ttk.Entry(win)
        date_entry.pack()
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        ttk.Label(win, text="Температура (например +20°C):").pack(pady=(10,0))
        temp_entry = ttk.Entry(win)
        temp_entry.pack()
        
        ttk.Label(win, text="Тип погоды:").pack(pady=(10,0))
        weather_combo = ttk.Combobox(win, values=["Солнечно", "Облачно", "Дождь", "Снег", "Туман", "Гроза"])
        weather_combo.pack()
        
        ttk.Label(win, text="Влажность (например 65%):").pack(pady=(10,0))
        humidity_entry = ttk.Entry(win)
        humidity_entry.pack()
        
        ttk.Label(win, text="Ветер (например 3 м/с):").pack(pady=(10,0))
        wind_entry = ttk.Entry(win)
        wind_entry.pack()
        
        ttk.Label(win, text="Заметки:").pack(pady=(10,0))
        notes_text = tk.Text(win, height=4, width=40)
        notes_text.pack()
        
        def save_new():
            date = date_entry.get().strip()
            temp = temp_entry.get().strip()
            wtype = weather_combo.get()
            humidity = humidity_entry.get().strip()
            wind = wind_entry.get().strip()
            notes = notes_text.get("1.0", tk.END).strip()
            
            if not date or not temp or not wtype:
                messagebox.showerror("Ошибка", "Заполните обязательные поля (дата, температура, тип погоды)")
                return
            
            new_record = {
                "date": date,
                "temp": temp,
                "weather_type": wtype,
                "humidity": humidity if humidity else "—",
                "wind": wind if wind else "—",
                "notes": notes
            }
            self.weather_records.append(new_record)
            self.save_weather_data()
            self.status_var.set(f"Добавлена запись от {date}")
            messagebox.showinfo("Успех", "Запись добавлена")
            win.destroy()
            # обновляем поиск (если нужно)
            self.search_records()
        
        ttk.Button(win, text="Сохранить", command=save_new).pack(pady=10)
    
    def edit_record_from_results(self):
        record = self.get_selected_record_from_results()
        if not record:
            return
        # Редактирование - можно реализовать аналогично add_new_record,
        # но для краткости пропустим (задание не требовало)
        messagebox.showinfo("Редактирование", "Функция редактирования будет добавлена позже")
    
    def show_favorites(self):
        """Отдельное окно со всеми избранными записями"""
        if not self.favorites:
            messagebox.showinfo("Информация", "Список избранного пуст")
            return
        
        fav_window = tk.Toplevel(self.root)
        fav_window.title("Избранные записи о погоде")
        fav_window.geometry("700x400")
        
        columns = ('date', 'weather_type', 'temp', 'humidity')
        tree = ttk.Treeview(fav_window, columns=columns, show='headings')
        tree.heading('date', text='Дата')
        tree.heading('weather_type', text='Погода')
        tree.heading('temp', text='Температура')
        tree.heading('humidity', text='Влажность')
        tree.column('date', width=100)
        tree.column('weather_type', width=120)
        tree.column('temp', width=80)
        tree.column('humidity', width=80)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for data in self.favorites.values():
            tree.insert('', tk.END, values=(
                data.get('date'), data.get('weather_type'), data.get('temp'), data.get('humidity')
            ))
        
        ttk.Button(fav_window, text="Закрыть", command=fav_window.destroy).pack(pady=10)

def main():
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()

if __name__ == "__main__":
    main()
