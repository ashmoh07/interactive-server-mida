import os, sys, time, socket, base64, threading
import tkinter as tk
from tkinter import messagebox, ttk
import pyautogui, cv2, numpy as np
import winreg as reg
from flask import Flask
from flask_socketio import SocketIO

# --- إعدادات النسخة النهائية ---
APP_NAME = "Mida Interactive Ultimate"
SERIAL_KEY = "MIDA-2026-PRO-99"

# دالة الحماية (تعمل على المحاكي بدون أخطاء)
def check_activation():
    try:
        key = reg.CreateKey(reg.HKEY_CURRENT_USER, r"Software\MidaUltimate")
        status, _ = reg.QueryValueEx(key, "Activated")
        return status == "YES"
    except: return False

def do_activate(code, root):
    if code == SERIAL_KEY:
        key = reg.OpenKey(reg.HKEY_CURRENT_USER, r"Software\MidaUltimate", 0, reg.KEY_ALL_ACCESS)
        reg.SetValueEx(key, "Activated", 0, reg.REG_SZ, "YES")
        messagebox.showinfo("Mida", "تم التفعيل بنجاح! جاري تشغيل السيرفر...")
        root.destroy()
        os.startfile(sys.argv[0]) # إعادة تشغيل البرنامج كخادم
    else:
        messagebox.showerror("خطأ", "السيريال غير صحيح")

# --- واجهة السيت أب الاحترافية ---
class ProfessionalSetup:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("500x350")
        self.root.configure(bg="#1e1e1e")
        
        # تصميم جمالي
        frame = tk.Frame(self.root, bg="#2d2d2d", bd=2, relief="flat")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=450, height=300)
        
        tk.Label(frame, text="MIDA INTERACTIVE", fg="#00ffcc", bg="#2d2d2d", font=("Segoe UI", 20, "bold")).pack(pady=20)
        tk.Label(frame, text="أدخل مفتاح المنتج للبدء:", fg="white", bg="#2d2d2d", font=("Segoe UI", 10)).pack()
        
        self.ent = tk.Entry(frame, font=("Consolas", 14), justify="center", bg="#3d3d3d", fg="white", insertbackground="white", bd=0)
        self.ent.pack(pady=15, padx=30, fill="x")
        
        # زر تفعيل بتصميم عصري
        btn = tk.Button(frame, text="تثبيت وتفعيل", command=lambda: do_activate(self.ent.get(), self.root),
                        bg="#00ffcc", fg="#1e1e1e", font=("Segoe UI", 12, "bold"), relief="flat", cursor="hand2")
        btn.pack(pady=20, ipadx=30)
        
        tk.Label(frame, text="© 2026 Mida Education Systems", fg="#777", bg="#2d2d2d", font=("Arial", 8)).pack(side="bottom", pady=5)
        self.root.mainloop()

# --- السيرفر وبث الشاشة ---
app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

def broadcast_screen():
    while True:
        try:
            screen = pyautogui.screenshot()
            frame = np.array(screen)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (854, 480)) # جودة عالية ومتوازنة
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
            encoded = base64.b64encode(buffer).decode('utf-8')
            socketio.emit('screen_frame', {'image': encoded})
            socketio.sleep(0.05)
        except: continue

if __name__ == "__main__":
    if not check_activation():
        ProfessionalSetup()
    else:
        # لو مفعل، يشتغل سيرفر في صمت
        print("Server is Live...")
        socketio.start_background_task(broadcast_screen)
        socketio.run(app, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)
