import json
import requests
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

API_KEY = "f2a9b9492c78431b2cf7f866" ## Ваш API ключ от https://www.exchangerate-api.com/
HISTORY_FILE = "history.json"

class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        self.currencies = []
        self.history = []

        self.load_currencies()
        self.create_widgets()
        self.load_history()

    def load_currencies(self):
        try:
            url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/USD"
            response = requests.get(url)
            data = response.json()

            if data["result"] != "success":
                raise Exception("Ошибка API")

            self.currencies = list(data["conversion_rates"].keys())

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить валюты:\n{e}"
            )
            self.root.destroy()

    def create_widgets(self):

        title = tk.Label(
            self.root,
            text="Currency Converter",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=15)

        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Из:").grid(
            row=0,
            column=0,
            padx=5,
            pady=5
        )

        self.from_currency = ttk.Combobox(
            form_frame,
            values=self.currencies,
            width=15,
            state="readonly"
        )
        self.from_currency.grid(row=0, column=1, padx=5)
        self.from_currency.set("USD")

        tk.Label(form_frame, text="В:").grid(
            row=0,
            column=2,
            padx=5
        )

        self.to_currency = ttk.Combobox(
            form_frame,
            values=self.currencies,
            width=15,
            state="readonly"
        )
        self.to_currency.grid(row=0, column=3, padx=5)
        self.to_currency.set("EUR")

        tk.Label(form_frame, text="Сумма:").grid(
            row=1,
            column=0,
            padx=5,
            pady=10
        )

        self.amount_entry = tk.Entry(form_frame, width=18)
        self.amount_entry.grid(row=1, column=1, padx=5)

        convert_button = tk.Button(
            form_frame,
            text="Конвертировать",
            command=self.convert_currency,
            bg="#4CAF50",
            fg="white",
            width=20
        )
        convert_button.grid(
            row=1,
            column=2,
            columnspan=2,
            padx=10
        )


        self.result_label = tk.Label(
            self.root,
            text="Результат: ",
            font=("Arial", 14)
        )
        self.result_label.pack(pady=10)

        columns = ("from", "to", "amount", "result")

        self.tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=12
        )

        self.tree.heading("from", text="Из")
        self.tree.heading("to", text="В")
        self.tree.heading("amount", text="Сумма")
        self.tree.heading("result", text="Результат")

        self.tree.column("from", width=100, anchor="center")
        self.tree.column("to", width=100, anchor="center")
        self.tree.column("amount", width=150, anchor="center")
        self.tree.column("result", width=150, anchor="center")

        self.tree.pack(padx=10, pady=10)

        buttons_frame = tk.Frame(self.root)
        buttons_frame.pack(pady=10)

        save_button = tk.Button(
            buttons_frame,
            text="Сохранить историю",
            command=self.save_history,
            width=20
        )
        save_button.grid(row=0, column=0, padx=10)

        load_button = tk.Button(
            buttons_frame,
            text="Загрузить историю",
            command=self.load_history,
            width=20
        )
        load_button.grid(row=0, column=1, padx=10)

    def validate_amount(self, amount):
        try:
            value = float(amount)

            if value <= 0:
                return False

            return True

        except ValueError:
            return False

    def convert_currency(self):

        amount = self.amount_entry.get()

        if not self.validate_amount(amount):
            messagebox.showwarning(
                "Ошибка",
                "Сумма должна быть положительным числом"
            )
            return

        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()

        try:
            url = (
                f"https://v6.exchangerate-api.com/"
                f"v6/{API_KEY}/latest/{from_curr}"
            )

            response = requests.get(url)
            data = response.json()

            if data["result"] != "success":
                raise Exception("Ошибка получения курса")

            rate = data["conversion_rates"][to_curr]

            result = float(amount) * rate

            result_text = (
                f"{amount} {from_curr} = "
                f"{result:.2f} {to_curr}"
            )

            self.result_label.config(text=result_text)

            history_item = {
                "from": from_curr,
                "to": to_curr,
                "amount": amount,
                "result": f"{result:.2f}"
            }

            self.history.append(history_item)

            self.tree.insert(
                "",
                tk.END,
                values=(
                    from_curr,
                    to_curr,
                    amount,
                    f"{result:.2f}"
                )
            )

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Ошибка конвертации:\n{e}"
            )

    def save_history(self):

        try:
            with open(
                HISTORY_FILE,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.history,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            messagebox.showinfo(
                "Успех",
                "История успешно сохранена"
            )

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Ошибка сохранения:\n{e}"
            )

    def load_history(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.history.clear()

        if not Path(HISTORY_FILE).exists():
            return

        try:
            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                self.history = json.load(file)

            for item in self.history:

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        item["from"],
                        item["to"],
                        item["amount"],
                        item["result"]
                    )
                )

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Ошибка загрузки:\n{e}"
            )
if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()