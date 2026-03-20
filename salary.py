import tkinter as tk
from tkinter import messagebox
import os
import datetime

# ================= 設定區 =================
FOLDER_PATH = os.path.join(os.getcwd(), "salary_cool_data") # 自動抓取路徑，避免權限錯誤
FILENAME = os.path.join(FOLDER_PATH, "record.csv")

if not os.path.exists(FOLDER_PATH):
    os.makedirs(FOLDER_PATH)
# =========================================

class SalaryCoolApp:
    def __init__(self, root):
        self.root = root
        self.root.title("💰 薪盡自然涼：生存壓力儀表板")
        self.root.geometry("400x650") # 視窗大小
        self.root.configure(bg="#f8f9fa")

        self.current_balance = 0
        self.total_income = 0
        
        self.setup_ui()
        self.load_data()
        self.refresh_display()

    def setup_ui(self):
        # --- 頂端標題區 ---
        self.header_frame = tk.Frame(self.root, bg="#212529", height=180)
        self.header_frame.pack(fill="x")
        
        tk.Label(self.header_frame, text="💰 薪 盡 自 然 涼 💰", bg="#212529", fg="#FFD700", 
                 font=("微軟正黑體", 16, "bold")).pack(pady=(15, 5))
        
        self.lbl_balance = tk.Label(self.header_frame, text="$0", bg="#212529", fg="#00FF00", 
                                    font=("Arial", 36, "bold"))
        self.lbl_balance.pack(pady=5)

        self.lbl_ratio = tk.Label(self.header_frame, text="生存壓力值：-- %", bg="#212529", fg="#adb5bd",
                                  font=("微軟正黑體", 10))
        self.lbl_ratio.pack(pady=(0, 15))

        # --- 發薪日設定區 ---
        setting_frame = tk.Frame(self.root, bg="#e9ecef")
        setting_frame.pack(pady=10, padx=30, fill="x")
        
        tk.Label(setting_frame, text="設定每月發薪日 (1-31):", bg="#e9ecef", font=("微軟正黑體", 9)).grid(row=0, column=0, padx=5, pady=5)
        self.ent_payday = tk.Entry(setting_frame, width=5, relief="flat")
        self.ent_payday.insert(0, "10")  # 預設為 10 號
        self.ent_payday.grid(row=0, column=1, padx=5, pady=5)
        tk.Button(setting_frame, text="套用", command=self.refresh_display, font=("微軟正黑體", 8), bg="#6c757d", fg="white", relief="flat").grid(row=0, column=2, padx=5)
        #讓使用者輸入發薪日
        
        # --- 生存數據看板 ---
        self.info_frame = tk.Frame(self.root, bg="white", relief="flat")
        self.info_frame.pack(pady=10, padx=30, fill="x")
        
        self.lbl_days = tk.Label(self.info_frame, text="📅 發薪倒數：-- 天", bg="white", font=("微軟正黑體", 11))
        self.lbl_days.pack(pady=8)
        
        self.lbl_daily = tk.Label(self.info_frame, text="🍞 每日可用：$ --", bg="white", font=("微軟正黑體", 11, "bold"))
        self.lbl_daily.pack(pady=8)

        # --- 狀態警示欄 ---
        self.lbl_status = tk.Label(self.root, text="系統分析中...", font=("微軟正黑體", 12), bg="#f8f9fa")
        self.lbl_status.pack(pady=10)

        # --- 輸入區域 ---
        input_box = tk.LabelFrame(self.root, text=" 快速記帳 ", bg="#f8f9fa", font=("微軟正黑體", 10))
        input_box.pack(pady=10, padx=30, fill="x")

        tk.Label(input_box, text="項目:", bg="#f8f9fa").grid(row=0, column=0, padx=5, pady=10)
        self.ent_item = tk.Entry(input_box, relief="flat", bg="#e9ecef")
        self.ent_item.grid(row=0, column=1, padx=5, pady=10)

        tk.Label(input_box, text="金額:", bg="#f8f9fa").grid(row=1, column=0, padx=5, pady=10)
        self.ent_amt = tk.Entry(input_box, relief="flat", bg="#e9ecef")
        self.ent_amt.grid(row=1, column=1, padx=5, pady=10)

        # --- 按鈕區 ---
        btn_frame = tk.Frame(self.root, bg="#f8f9fa")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="💰 收入補血", bg="#28a745", fg="white", width=12, relief="flat",
                  command=lambda: self.add_record("收入")).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="💸 支出失血", bg="#dc3545", fg="white", width=12, relief="flat",
                  command=lambda: self.add_record("支出")).grid(row=0, column=1, padx=10)

    def load_data(self):
        self.current_balance = 0
        self.total_income = 0
        if os.path.exists(FILENAME):
            with open(FILENAME, "r", encoding="utf-8-sig") as f:
                for line in f:
                    d = line.strip().split(",")
                    if len(d) == 4:
                        amt = int(d[2])
                        self.current_balance += amt
                        if amt > 0:
                            self.total_income += amt

    def refresh_display(self):
        # 讀取介面上的發薪日
        try:
            user_payday = int(self.ent_payday.get())
            if not (1 <= user_payday <= 31):
                raise ValueError
        except ValueError:
            messagebox.showerror("錯誤", "發薪日請輸入 1 到 31 之間的數字")
            user_payday = 10 # 報錯後暫時用預設
            self.ent_payday.delete(0, tk.END)
            self.ent_payday.insert(0, "10")

        today = datetime.date.today()
        # 動態計算下一個發薪日
        if today.day >= user_payday:
            month = today.month + 1
            year = today.year
            if month > 12:
                month = 1
                year += 1
            # 防止設定 31 號但該月只有 30 天的情況
            try:
                next_pay = datetime.date(year, month, user_payday)
            except ValueError: # 如果該月天數不足，自動跳到該月最後一天
                next_pay = datetime.date(year, month + 1, 1) - datetime.timedelta(days=1)
        else:
            try:
                next_pay = datetime.date(today.year, today.month, user_payday)
            except ValueError:
                next_pay = datetime.date(today.year, today.month + 1, 1) - datetime.timedelta(days=1)
        
        days_left = (next_pay - today).days
        
        self.lbl_balance.config(text=f"${self.current_balance}")
        
        pressure_ratio = (self.current_balance / self.total_income * 100) if self.total_income > 0 else 0
        self.lbl_ratio.config(text=f"生存壓力值：{pressure_ratio:.1f} % (總收入 ${self.total_income})")

        daily = self.current_balance / days_left if days_left > 0 else self.current_balance
        self.lbl_days.config(text=f"📅 發薪倒數：還有 {days_left} 天 ({user_payday}號發薪)")
        self.lbl_daily.config(text=f"🍞 每日生存預算：{int(daily)} 元")

        # 顏色邏輯
        if self.current_balance <= 0:
            self.lbl_balance.config(fg="#ff6b6b")
            self.lbl_status.config(text="🚨 錢包涼去了......", fg="#ff6b6b")
        elif pressure_ratio < 15:
            self.lbl_balance.config(fg="#fd7e14")
            self.lbl_status.config(text="⚠️ 錢包低溫警報！", fg="#fd7e14")
        elif pressure_ratio < 40:
            self.lbl_balance.config(fg="#fcc419")
            self.lbl_status.config(text="⚖️ 錢包尚有餘溫", fg="#fcc419")
        else:
            self.lbl_balance.config(fg="#51cf66")
            self.lbl_status.config(text="😎 錢包溫度適中", fg="#51cf66")

    def add_record(self, kind):
        try:
            item = self.ent_item.get()
            amt = int(self.ent_amt.get())
            if not item: return

            final_amt = abs(amt) if kind == "收入" else -abs(amt)
            now = datetime.date.today().strftime("%Y-%m-%d")

            with open(FILENAME, "a", encoding="utf-8-sig") as f:
                f.write(f"{now},{item},{final_amt},{kind}\n")

            self.current_balance += final_amt
            if final_amt > 0:
                self.total_income += final_amt
                
            self.refresh_display()
            self.ent_item.delete(0, tk.END)
            self.ent_amt.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("錯誤", "金額請輸入數字喔！")

if __name__ == "__main__":
    root = tk.Tk()
    app = SalaryCoolApp(root)
    root.mainloop()
