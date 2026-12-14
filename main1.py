import os
import sys
from kivy.lang import Builder
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty
import os
import sys
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivy.animation import Animation


#_______________________Hover___________________________________
from kivy.core.window import Window
from kivy.properties import BooleanProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.button import Button
from kivy.uix.slider import Slider


from kivy.core.window import Window
from kivy.properties import BooleanProperty

class HoverBehavior:
    hovered = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Window.bind(mouse_pos=self._on_mouse_pos)

    def _on_mouse_pos(self, *args):
        # اگر ویجت از صفحه خارج شد، حتماً cursor رو برگردون
        if not self.get_root_window():
            if self.hovered:
                self.hovered = False
                self.on_hover(False)   # ✅ این خط مشکل "روی hand موندن" رو حل می‌کنه
            return

        inside = self.collide_point(*self.to_widget(*Window.mouse_pos))
        if inside != self.hovered:
            self.hovered = inside
            self.on_hover(inside)

    def on_hover(self, inside: bool):
        pass

    def on_parent(self, instance, parent):
        # اگر ویجت از parent جدا شد (screen عوض شد)، cursor رو ریست کن
        if parent is None and self.hovered:
            self.hovered = False
            self.on_hover(False)



class HoverButton(HoverBehavior, Button):
    def on_hover(self, inside: bool):
        if self.disabled:
            return
        Window.set_system_cursor("hand" if inside else "arrow")


class HoverSlider(HoverBehavior, Slider):
    def on_hover(self, inside: bool):
        if self.disabled:
            return
        # برای اسلایدر افقی (بهتر از hand)
        Window.set_system_cursor("size_we" if inside else "arrow")
        # اگر دیدی size_we روی سیستم‌ت جواب نداد:
        # Window.set_system_cursor("hand" if inside else "arrow")



from kivymd.uix.button import MDRaisedButton

class HoverMDRaisedButton(HoverBehavior, MDRaisedButton):
    def on_hover(self, inside: bool):
        if self.disabled:
            return
        Window.set_system_cursor("hand" if inside else "arrow")

from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.properties import ListProperty

class RoundedButton(HoverBehavior, Button):
    bg_color = ListProperty([0.5, 0.5, 0.5, 1.0])

    def on_hover(self, inside: bool):
        if self.disabled:
            Window.set_system_cursor("arrow")
            return
        Window.set_system_cursor("hand" if inside else "arrow")

from kivy.uix.spinner import Spinner
from kivy.core.window import Window

class HoverSpinner(HoverBehavior, Spinner):
    def on_hover(self, inside: bool):
        if self.disabled:
            Window.set_system_cursor("arrow")
            return
        Window.set_system_cursor("hand" if inside else "arrow")



#------------------------------------------------------------------------
if getattr(sys, 'frozen', False):  # وقتی EXE ساخته شده
    base_path = sys._MEIPASS
    mp_bin_path = os.path.join(base_path, "mediapipe/modules")
    os.environ["MEDIAPIPE_BINS"] = mp_bin_path
else:
    mp_bin_path = "C:/Users/elecomp/AppData/Local/Programs/Python/Python311/Lib/site-packages/mediapipe/modules"
    os.environ["MEDIAPIPE_BINS"] = mp_bin_path

import mediapipe as mp
import math
import cv2
from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.properties import NumericProperty, ListProperty
from kivy.graphics.texture import Texture
#from bidi.algorithm import get_display
import sqlite3
#-------------------------------------------------------------------------


def fix_farsi(text):
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)


# MediaPipe
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

#---------------database_______________
import shutil

def get_db_path(db_name):
    if hasattr(sys, "_MEIPASS"):
        exe_dir = os.path.dirname(sys.executable)
        db_path = os.path.join(exe_dir, db_name)

        # اگر دیتابیس کنار exe وجود نداره، از داخل exe کپی کن
        if not os.path.exists(db_path):
            shutil.copy(os.path.join(sys._MEIPASS, db_name), db_path)

        return db_path
    else:
        return os.path.join(os.path.abspath("."), db_name)


#----------------kivi------------------
import os
import sys
from kivy.lang import Builder

def resource_path(filename):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.abspath("."), filename)

Builder.load_file(resource_path("Myapp.kv"))



cap = cv2.VideoCapture(0)

#-----------------picture--------------------------



# ---------------- محاسبه زاویه امن ----------------
def calculate_angle_safe(a, b, c):
    # بررسی نقاط معتبر
    for point in [a, b, c]:
        if point is None or (point.x == 0 and point.y == 0):
            return None  # مقدار نامشخص

    a = [a.x, a.y]
    b = [b.x, b.y]
    c = [c.x, c.y]

    ba = [a[0] - b[0], a[1] - b[1]]
    bc = [c[0] - b[0], c[1] - b[1]]

    cos_angle = (ba[0] * bc[0] + ba[1] * bc[1]) / (math.hypot(*ba) * math.hypot(*bc) + 1e-6)
    cos_angle = max(min(cos_angle, 1.0), -1.0)  # جلوگیری از خطای acos
    angle = math.degrees(math.acos(cos_angle))
    return int(angle)


# ---------------- اتصالات اختصاصی هر مفصل ----------------
ELBOW_CONNECTIONS = [
    (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_ELBOW),
    (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_WRIST),
    (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_ELBOW),
    (mp_pose.PoseLandmark.RIGHT_ELBOW, mp_pose.PoseLandmark.RIGHT_WRIST),
]

WRIST_CONNECTIONS = [
    (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_WRIST),
    (mp_pose.PoseLandmark.LEFT_WRIST, mp_pose.PoseLandmark.LEFT_INDEX),
    (mp_pose.PoseLandmark.RIGHT_ELBOW, mp_pose.PoseLandmark.RIGHT_WRIST),
    (mp_pose.PoseLandmark.RIGHT_WRIST, mp_pose.PoseLandmark.RIGHT_INDEX),
]

KNEE_CONNECTIONS = [
    (mp_pose.PoseLandmark.LEFT_HIP, mp_pose.PoseLandmark.LEFT_KNEE),
    (mp_pose.PoseLandmark.LEFT_KNEE, mp_pose.PoseLandmark.LEFT_ANKLE),
    (mp_pose.PoseLandmark.RIGHT_HIP, mp_pose.PoseLandmark.RIGHT_KNEE),
    (mp_pose.PoseLandmark.RIGHT_KNEE, mp_pose.PoseLandmark.RIGHT_ANKLE),
]

ANKLE_CONNECTIONS = [
    (mp_pose.PoseLandmark.LEFT_KNEE, mp_pose.PoseLandmark.LEFT_ANKLE),
    (mp_pose.PoseLandmark.LEFT_ANKLE, mp_pose.PoseLandmark.LEFT_FOOT_INDEX),
    (mp_pose.PoseLandmark.RIGHT_KNEE, mp_pose.PoseLandmark.RIGHT_ANKLE),
    (mp_pose.PoseLandmark.RIGHT_ANKLE, mp_pose.PoseLandmark.RIGHT_FOOT_INDEX),
]

SHOULDER_CONNECTIONS = [
    (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_SHOULDER),
    (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_HIP),
    (mp_pose.PoseLandmark.RIGHT_ELBOW, mp_pose.PoseLandmark.RIGHT_SHOULDER),
    (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_HIP),
]

NECK_CONNECTIONS = [
    (mp_pose.PoseLandmark.NOSE, mp_pose.PoseLandmark.LEFT_EAR),
    (mp_pose.PoseLandmark.NOSE, mp_pose.PoseLandmark.RIGHT_EAR),
    (mp_pose.PoseLandmark.LEFT_EAR, mp_pose.PoseLandmark.LEFT_SHOULDER),
    (mp_pose.PoseLandmark.RIGHT_EAR, mp_pose.PoseLandmark.RIGHT_SHOULDER),
    (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.RIGHT_SHOULDER),
]

# ---------------- رسم خطوط سفارشی ----------------
def draw_custom_connections(frame, landmarks, connections, color=(0,255,0)):
    for start_idx, end_idx in connections:
        start = landmarks[start_idx]
        end = landmarks[end_idx]
        x1, y1 = int(start.x*frame.shape[1]), int(start.y*frame.shape[0])
        x2, y2 = int(end.x*frame.shape[1]), int(end.y*frame.shape[0])
        bgr_color = tuple(int(c*255) for c in color) if max(color) <= 1 else color
        cv2.line(frame, (x1, y1), (x2, y2), bgr_color, 3)


# -------- Login --------
import sqlite3
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty
import arabic_reshaper
from bidi.algorithm import get_display


# --- Persian/Farsi text fix ---
def fix_farsi(text: str) -> str:
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)


def get_db_path(db_name: str) -> str:
    # اگر بعداً exe ساختی می‌تونی اینجا resource_path بذاری
    return db_name


class LoginScreen(Screen):

    login_error_text = StringProperty("")

    def digits_only(self, value: str) -> str:
        # فقط 0-9 انگلیسی
        return "".join(ch for ch in (value or "") if "0" <= ch <= "9")

    def on_username_text(self, instance, value: str):
        filtered = self.digits_only(value)
        if value != filtered:
            instance.text = filtered

    def on_password_text(self, instance, value: str):
        filtered = self.digits_only(value)
        if value != filtered:
            instance.text = filtered
    def show_error(self, message: str):
        # نمایش پیام خطا (فارسی/RTL درست)
        msg = fix_farsi(message)
        self.login_error_text = msg  # اگر جایی بایند کردی
        if "login_error" in self.ids:
            self.ids.login_error.text = msg

    def clear_error(self):
        self.login_error_text = ""
        if "login_error" in self.ids:
            self.ids.login_error.text = ""

    def validate_login(self, username: str, password: str):
        username = (username or "").strip()
        password = (password or "").strip()

        # ===== Field validation =====
        if not username and not password:
            self.show_error("Username and password not entered.")
            return

        if not username or not password:
            self.show_error("All fields are required.")
            return

        # ===== DB validation =====
        db_path = get_db_path("phy.db")
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name FROM Doctors WHERE username=? AND password=?",
                (username, password)
            )
            doctor = cursor.fetchone()
        except Exception as e:
            self.show_error(f"Database error: {e}")
            return
        finally:
            try:
                conn.close()
            except Exception:
                pass

        if not doctor:
            self.show_error("The username or password is incorrect.")
            return

        # ===== Success =====
        self.clear_error()

        doctor_id, doctor_name = doctor

        # انتقال اطلاعات به صفحه patients
        try:
            patients_screen = self.manager.get_screen("patients")
            patients_screen.doctor_id = doctor_id
            patients_screen.doctor_name_real = doctor_name
        except Exception:
            # اگر patients یا پراپرتی‌ها نبود، لااقل لاگین رو قطع نکن
            pass

        # رفتن به patients
        if self.manager:
            self.manager.current = "patients"

    # ===== Enter key focus flow (used by KV) =====
    def on_enter_username(self):
        # Enter روی Username -> فوکوس روی Password
        if "login_password" in self.ids:
            self.ids.login_password.focus = True

    def on_enter_password(self):
        # Enter روی Password -> کلیک Login
        if "login_btn" in self.ids:
            self.ids.login_btn.trigger_action()



# -------- Patients --------
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.properties import StringProperty
import sqlite3
import arabic_reshaper
from bidi.algorithm import get_display

def fix_farsi(text):
    return get_display(arabic_reshaper.reshape(text))

def get_db_path(db_name):
    # مسیر دیتابیس رو مشخص کن؛ اگر تغییر لازم بود این تابع را ویرایش کن
    return db_name

class PatientsScreen(Screen):
    doctor_display_name = StringProperty("")
    add_patient_text = StringProperty("")

    doctor_id = None
    doctor_name_real = None

    def only_english(self, substring, from_undo):
        return ''.join(c for c in substring if c.isascii())

    def on_enter(self):
        if self.doctor_id is None:
            return
        self.doctor_display_name = fix_farsi(self.doctor_name_real)
        self.add_patient_text = fix_farsi("Add new patient")
        self.load_patients()

    # ------------ بارگذاری بیماران ------------
    def load_patients(self):
        container = self.ids.patients_container
        container.clear_widgets()

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        # 🔹 تغییر اصلی: مرتب‌سازی بیماران جدیدترین‌ها اول
        cursor.execute(
            "SELECT id, name, age, gender FROM Patients WHERE doctor_id=? ORDER BY id DESC",
            (self.doctor_id,)
        )
        patients = cursor.fetchall()
        conn.close()

        for p in patients:
            patient_dict = {"id": p[0], "name": p[1], "age": p[2], "gender": p[3]}
            container.add_widget(self.create_patient_card(patient_dict))

    # ------------ ساخت Card بیمار با متن جنسیت ------------
    def create_patient_card(self, patient):
        gender_text = "Man" if patient["gender"] == "male" else "Woman"
        card = BoxLayout(orientation="horizontal", size_hint_y=None, height=80, padding=[20, 10], spacing=10)

        from kivy.graphics import Color, RoundedRectangle
        with card.canvas.before:
            Color(0.18, 0.18, 0.22, 1)
            rect = RoundedRectangle(pos=card.pos, size=card.size, radius=[15,15,15,15])
        card.bind(pos=lambda i,v: setattr(rect, 'pos', i.pos))
        card.bind(size=lambda i,v: setattr(rect, 'size', i.size))

        # Label بیمار چپ‌چین با جنسیت به صورت متن
        info = Label(
            text=fix_farsi(f"📋 {patient['name']} | ⏳ {patient['age']} | {gender_text}"),
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            font_size=24,
            color=(1, 1, 1, 1),
            halign="left",
            valign="middle"
        )
        info.bind(width=lambda i,v: setattr(i, "text_size", (v, None)))

        # دکمه Visit (به تاریخچه بیمار وصل شد)
        btn = HoverButton(
            text=fix_farsi("🔎 Visit"),
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            size_hint_x=None,
            font_size=24,
            width=160,
            background_normal="",
            background_color=(0.4, 0.8, 0.4, 1),
            color=(0, 0, 0, 1),
            on_press=lambda x, pid=patient["id"], pname=patient["name"]: self.view_patient_history(pid, pname)
        )

        card.add_widget(info)
        card.add_widget(btn)
        return card

    # ------------ مشاهده تاریخچه بیمار ------------
    def view_patient_history(self, patient_id, patient_name):
        history_screen = self.manager.get_screen("patient_history")
        history_screen.patient_id = patient_id
        history_screen.patient_name = patient_name
        self.manager.current = "patient_history"

    # ------------ افزودن بیمار جدید ------------
    def add_dummy_patient(self):
        self.show_add_patient_popup()

    # ------------ Popup افزودن بیمار ------------
    def show_add_patient_popup(self):
        layout = BoxLayout(orientation="vertical", spacing=15, padding=15)

        name_input = TextInput(
            hint_text=fix_farsi("👤 Patient Name"),
            multiline=False,
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            halign="left",
            font_size=24,
            foreground_color=(0,0,0,1),
            size_hint_y=None,
            height=50,
            input_filter=self.only_english
        )

        age_input = TextInput(
            hint_text=fix_farsi("⏳ Age"),
            multiline=False,
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            halign="left",
            font_size=24,
            foreground_color=(0,0,0,1),
            size_hint_y=None,
            height=50,
            input_filter="int"
        )

        gender_spinner = Spinner(
            text="⚧ Gender selection",
            values=["Male", "Female"],
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            font_size=24,
            size_hint_y=None,
            height=50,
            background_color=(0.4,0.2,0.7,1),
            color=(1,1,1,1)
        )

        notes_input = TextInput(
            hint_text="📝 Note (optional)",
            multiline=True,
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            halign="left",
            font_size=24,
            foreground_color=(0,0,0,1),
            size_hint_y=None,
            height=80
        )

        error_label = Label(
            text="",
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            color=(1, 0.3, 0.3, 1),
            size_hint_y=None,
            height=30
        )

        popup = Popup(
            title="➕ Add new patient",
            content=layout,
            size_hint=(0.85,0.7)
        )

        def submit_patient(instance):
            name = name_input.text.strip()
            age = age_input.text.strip()
            gender_text = gender_spinner.text
            if not name or not age or gender_text == "⚧ Gender selection":
                error_label.text = fix_farsi("❌ Please fill in all required fields.")
                return
            gender_value = "male" if gender_text=="Male" else "female"
            self.add_patient_to_db(name, age, gender_value, notes_input.text, popup)

        add_btn = HoverButton(
            text="✅ Register patient",
            size_hint_y=None,
            height=50,
            background_normal="",
            background_color=(0.5,0.2,0.7,1),
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            font_size=24,
            on_press=submit_patient
        )

        cancel_btn = HoverButton(
            text="❌ Cancel",
            size_hint_y=None,
            height=45,
            background_normal="",
            background_color=(0.3,0.3,0.3,1),
            font_name="C:/Windows/Fonts/seguiemj.ttf",
            font_size=24,
            on_press=lambda x: popup.dismiss()
        )

        layout.add_widget(name_input)
        layout.add_widget(age_input)
        layout.add_widget(gender_spinner)
        layout.add_widget(notes_input)
        layout.add_widget(error_label)
        layout.add_widget(add_btn)
        layout.add_widget(cancel_btn)

        popup.open()

    # ------------ ذخیره بیمار در دیتابیس ------------
    def add_patient_to_db(self, name, age, gender, notes, popup):
        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Patients (doctor_id, name, age, gender, notes) VALUES (?, ?, ?, ?, ?)",
            (self.doctor_id, name, int(age), gender, notes)
        )
        conn.commit()
        conn.close()
        popup.dismiss()
        self.load_patients()  # 🔹 بیمار جدید بالای لیست نمایش داده می‌شود

#-------------PatientHistoryScreen____________________
from kivy.uix.button import Button
from kivy.uix.stencilview import StencilView
from kivy.properties import StringProperty, NumericProperty, ListProperty
from kivy.core.window import Window
from kivy.animation import Animation


class IconImageButton(Button, StencilView):
    # مسیر عکس
    source = StringProperty("")

    # افکت‌ها
    scale = NumericProperty(1.0)
    glow = NumericProperty(0.0)

    # ظاهر کارت
    radius = NumericProperty(24)
    accent_rgba = ListProperty([0.2, 0.9, 1.0, 1.0])  # رنگ glow/outline

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # حذف ظاهر پیشفرض Button
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.border = (0, 0, 0, 0)

        self._hovered = False
        Window.bind(mouse_pos=self._on_mouse_pos)

    def _set_cursor(self, inside: bool):
        if self.disabled:
            Window.set_system_cursor("arrow")
            return
        Window.set_system_cursor("hand" if inside else "arrow")

    def _on_mouse_pos(self, window, pos):
        # اگر ویجت از صفحه خارج شد، هم افکت رو صفر کن هم cursor رو ریست کن
        if not self.get_root_window():
            if self._hovered:
                self._hovered = False
                self._set_cursor(False)  # ✅ جلوگیری از گیر کردن روی hand
            return

        inside = self.collide_point(*self.to_widget(*pos))

        # فقط وقتی وضعیت تغییر می‌کنه cursor رو عوض کن (لگ کمتر)
        if inside != self._hovered:
            self._hovered = inside
            self._set_cursor(inside)

        # انیمیشن hover
        Animation.cancel_all(self, "scale", "glow")
        if inside:
            Animation(scale=1.035, glow=1.0, duration=0.12, t="out_quad").start(self)
        else:
            Animation(scale=1.0, glow=0.0, duration=0.14, t="out_quad").start(self)

    def on_parent(self, instance, parent):
        # وقتی از parent جدا شد (مثلاً screen عوض شد)، cursor رو برگردون
        if parent is None and self._hovered:
            self._hovered = False
            self._set_cursor(False)

    def on_press(self):
        Animation.cancel_all(self, "scale")
        Animation(scale=0.985, duration=0.06, t="out_quad").start(self)
        return super().on_press()

    def on_release(self):
        # به حالت hover یا عادی برگرد
        Animation.cancel_all(self, "scale")
        Animation(scale=1.035 if self.glow > 0.2 else 1.0, duration=0.10, t="out_quad").start(self)
        return super().on_release()

    def on_disabled(self, instance, value):
        # اگر disable شد، cursor حتماً arrow
        if value:
            self._hovered = False
            self._set_cursor(False)

# ---------- صفحه تاریخچه بیمار ----------
from kivy.uix.screenmanager import Screen
from kivy.uix.label import Label
from kivy.properties import StringProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.graphics import Color, RoundedRectangle
import sqlite3

class PatientHistoryScreen(Screen):
    patient_name = StringProperty("")  # اسم بیمار
    patient_id = None  # شناسه بیمار

    # ===== ورود به Evaluation (Session) =====
    def go_to_evaluation(self):
        session_screen = self.manager.get_screen("session")
        session_screen.current_patient_id = self.patient_id
        session_screen.patient_name = self.patient_name
        self.manager.current = "session"

    # ===== ورود به Exercise =====
    def go_to_exercise(self):
        self.manager.current = "patient_history"

    # ===== ورود به History دیگر (اختیاری) =====
    def go_to_history(self):
        history_screen = self.manager.get_screen("history")
        history_screen.patient_id = self.patient_id
        history_screen.patient_name = self.patient_name
        self.manager.current = "history"

    # ===== دکمه بازگشت =====
    def go_back(self):
        self.manager.current = "patients"

    # ===== متد بارگذاری جلسات =====
    def load_sessions(self):
        """بارگذاری جلسات بیمار از دیتابیس و نمایش در GridLayout"""
        if not self.patient_id:
            return

        # بررسی existence of sessions_grid
        if not hasattr(self.ids, 'sessions_grid'):
            print("⚠️ sessions_grid not found in KV")
            return

        conn = sqlite3.connect("phy.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT date, duration, notes FROM Sessions WHERE patient_id=? ORDER BY date DESC",
            (self.patient_id,)
        )
        sessions = cursor.fetchall()
        conn.close()

        grid = self.ids.sessions_grid
        grid.clear_widgets()

        if not sessions:
            lbl = Label(
                text="No sessions found",
                font_name="C:/Windows/Fonts/seguiemj.ttf",
                font_size=20,
                halign="center",
                valign="middle",
                size_hint_y=None,
                height=50,
                text_size=(self.width*0.9, None)
            )
            grid.add_widget(lbl)
            return

        for session in sessions:
            date, duration, notes = session

            # کارت هر جلسه
            card = FloatLayout(size_hint_y=None, height=80)
            with card.canvas.before:
                Color(0.2, 0.2, 0.25, 1)
                card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[15])
            card.bind(pos=lambda inst, val: setattr(card.bg, 'pos', val),
                      size=lambda inst, val: setattr(card.bg, 'size', val))

            lbl = Label(
                text=f"📅 {date} | ⏱ {duration} min | 📝 {notes}",
                font_name="C:/Windows/Fonts/seguiemj.ttf",
                font_size=18,
                color=(0.9,0.9,0.9,1),
                halign="left",
                valign="middle",
                size_hint_y=None,
                height=80,
                text_size=(self.width*0.85, None)
            )
            card.add_widget(lbl)
            grid.add_widget(card)
#---------------Session--------------------------------
import sqlite3
from datetime import datetime
from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.properties import StringProperty

# اگر TextInput رو جای دیگه import نکردی، این رو هم لازم داری:
from kivy.uix.textinput import TextInput


def gregorian_to_jalali(gy: int, gm: int, gd: int):
    """
    Convert Gregorian date to Jalali (Shamsi).
    Returns (jy, jm, jd)
    """
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy = 979
        gy -= 1600
    else:
        jy = 0
        gy -= 621

    gy2 = gy + 1 if gm > 2 else gy
    days = (365 * gy) + ((gy2 + 3) // 4) - ((gy2 + 99) // 100) + ((gy2 + 399) // 400) - 80 + gd + g_d_m[gm - 1]

    jy += 33 * (days // 12053)
    days %= 12053

    jy += 4 * (days // 1461)
    days %= 1461

    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365

    if days < 186:
        jm = 1 + (days // 31)
        jd = 1 + (days % 31)
    else:
        jm = 7 + ((days - 186) // 30)
        jd = 1 + ((days - 186) % 30)

    return jy, jm, jd


def jalali_today_str() -> str:
    now = datetime.today()
    jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
    return f"{jy:04d}-{jm:02d}-{jd:02d}"


class SessionScreen(Screen):
    current_patient_id = None
    current_session_id = None
    patient_name = StringProperty("")

    def on_enter(self):
        Clock.schedule_once(self.setup_screen, 0.1)

    class EnglishOnlyTextInput(TextInput):
        def insert_text(self, substring, from_undo=False):
            filtered = ''.join(ch for ch in substring if ord(ch) < 128)
            return super().insert_text(filtered, from_undo=from_undo)

    def setup_screen(self, dt):
        # Load patient name
        if self.current_patient_id:
            conn = sqlite3.connect("phy.db")
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM Patients WHERE id=?", (self.current_patient_id,))
            patient = cursor.fetchone()
            conn.close()

            if patient:
                self.patient_name = patient[0]
                if "patient_label" in self.ids:
                    self.ids.patient_label.text = f"🧑‍🦱 {self.patient_name}"
            else:
                self.patient_name = ""
                if "patient_label" in self.ids:
                    self.ids.patient_label.text = "Patient not found"

        # Setup TextInput fields
        for tid in ["date_input", "notes_input"]:
            if tid in self.ids:
                ti = self.ids[tid]
                ti.halign = "left"
                ti.padding = [10, 10, 10, 10]
                ti.write_tab = False
                ti.text_validate_unfocus = False
                ti.font_name = "C:/Windows/Fonts/seguiemj.ttf"
                ti.font_size = 28
                ti.foreground_color = (0, 0, 0, 1)

        # Setup Spinner (Duration)
        if "duration_spinner" in self.ids:
            sp = self.ids.duration_spinner
            sp.font_name = "C:/Windows/Fonts/seguiemj.ttf"
            sp.font_size = 24
            if not sp.text:
                sp.text = "30 min"

        # ✅ Set today's date automatically in Jalali (Shamsi)
        if "date_input" in self.ids:
            self.ids.date_input.text = jalali_today_str()
            self.ids.date_input.readonly = True

        # Clear previous error
        if "error_label" in self.ids:
            self.ids.error_label.text = ""

    def save_session(self):
        if not self.current_patient_id:
            self.ids.error_label.text = "❌ No patient selected!"
            return

        date = self.ids.date_input.text.strip() if "date_input" in self.ids else ""
        notes = self.ids.notes_input.text.strip() if "notes_input" in self.ids else ""

        duration_text = self.ids.duration_spinner.text.strip() if "duration_spinner" in self.ids else ""
        if not duration_text:
            self.ids.error_label.text = "❌ Duration is required!"
            return

        try:
            duration = int(duration_text.split()[0])  # "90 min" -> 90
        except Exception:
            self.ids.error_label.text = "❌ Invalid duration!"
            return

        conn = sqlite3.connect("phy.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Sessions (patient_id, date, duration, notes) VALUES (?, ?, ?, ?)",
            (self.current_patient_id, date, duration, notes)
        )
        conn.commit()

        self.current_session_id = cursor.lastrowid
        conn.close()

        main_screen = self.manager.get_screen("main")
        main_screen.load_patient(
            patient_id=self.current_patient_id,
            session_id=self.current_session_id
        )
        self.manager.current = "main"

    def cancel(self):
        self.manager.current = "patient_history"

#__________________PatientHisory____________
import sqlite3
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, NumericProperty
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, RoundedRectangle
from kivy.core.text import LabelBase
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.behaviors import ButtonBehavior
from kivy.metrics import dp
from kivy.core.window import Window

# ✅ فقط همین فونت
EMOJI_FONT_PATH = "C:/Windows/Fonts/seguiemj.ttf"
LabelBase.register(name="seguiemj", fn_regular=EMOJI_FONT_PATH)

# نسبت عرض ستون‌ها (Notes عریض‌تر)
COL_WEIGHTS = [0.14, 0.12, 0.18, 0.12, 0.12, 0.32]


def _preview(text: str, limit: int = 120) -> str:
    t = (text or "").strip()
    if len(t) <= limit:
        return t
    return t[:limit].rstrip() + " …"


class ClickableRow(HoverBehavior, ButtonBehavior, GridLayout):
    """
    کل سطر کلیک‌پذیر + Hover cursor
    - tap واقعی (بدون drag) => باز شدن Notes
    - hover => cursor hand
    """
    full_notes = StringProperty("")
    _moved = False
    _down_inside = False
    _pop_is_open = False

    def on_hover(self, inside: bool):
        if self.disabled:
            Window.set_system_cursor("arrow")
            return
        Window.set_system_cursor("hand" if inside else "arrow")

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._moved = False
            self._down_inside = True
        else:
            self._down_inside = False
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        # اگر کاربر drag کرد، یعنی قصد اسکرول داشته
        if self._down_inside and self.collide_point(*touch.pos):
            self._moved = True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        ret = super().on_touch_up(touch)

        if self._down_inside and (not self._moved) and self.collide_point(*touch.pos):
            self.open_notes_popup()
            return True

        return ret

    def open_notes_popup(self):
        # جلوگیری از باز شدن چندباره
        if self._pop_is_open:
            return
        self._pop_is_open = True

        root = BoxLayout(orientation="vertical", spacing=10, padding=10)

        sv = ScrollView(do_scroll_x=False)
        txt = Label(
            text=self.full_notes or "",
            font_name=EMOJI_FONT_PATH,
            font_size=16,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        txt.bind(
            width=lambda inst, w: setattr(inst, "text_size", (w, None)),
            texture_size=lambda inst, ts: setattr(inst, "height", ts[1]),
        )
        sv.add_widget(txt)

        # فرض: HoverButton رو قبلاً داری
        btn = HoverButton(
            text="Close",
            font_name=EMOJI_FONT_PATH,
            size_hint_y=None,
            height=dp(44),
        )

        root.add_widget(sv)
        root.add_widget(btn)

        pop = Popup(
            title="📝 Notes",
            title_font=EMOJI_FONT_PATH,
            content=root,
            size_hint=(0.85, 0.85),
            auto_dismiss=True,
        )

        # وقتی بسته شد، اجازه باز شدن مجدد بده + cursor هم برگرده
        def _on_dismiss(*args):
            self._pop_is_open = False
            Window.set_system_cursor("arrow")

        pop.bind(on_dismiss=_on_dismiss)

        btn.bind(on_release=pop.dismiss)
        pop.open()


class PatientHistoryDetailScreen(Screen):
    patient_name = StringProperty("")
    patient_id = NumericProperty(None)

    def on_pre_enter(self):
        if self.patient_id is None:
            self.manager.current = "patient_history"
            return
        self.load_sessions()

    def on_leave(self, *args):
        # بیمه برای اینکه cursor جایی گیر نکنه
        Window.set_system_cursor("arrow")

    def go_back(self):
        self.manager.current = "patient_history"

    def load_sessions(self):
        """Load sessions from DB and display table: one row per joint (with session notes)."""
        if "sessions_grid" not in self.ids:
            print("⚠️ sessions_grid not found in KV")
            return

        grid = self.ids.sessions_grid
        grid.clear_widgets()

        if self.patient_id is None:
            return

        conn = sqlite3.connect("phy.db")  # اگر DB شما Phy.db است، همینجا را عوض کن
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, date, duration, notes FROM Sessions WHERE patient_id=? ORDER BY id DESC",
            (self.patient_id,),
        )
        sessions = cursor.fetchall()

        # ===== Header =====
        header_titles = ["📅 Date", "⏱ Duration", "🦴 Joint(s)", "📉 Min Angle", "📈 Max Angle", "📝 Notes"]
        header_layout = GridLayout(
            cols=len(header_titles),
            size_hint_y=None,
            height=40,
            spacing=5,
            padding=[5, 5, 5, 5],
        )

        for idx, title in enumerate(header_titles):
            lbl = Label(
                text=title,
                font_size=18,
                font_name=EMOJI_FONT_PATH,
                color=(1, 1, 1, 1),
                bold=True,
                halign="center",
                valign="middle",
                size_hint_x=COL_WEIGHTS[idx],
                size_hint_y=None,
                height=40,
            )
            lbl.bind(size=lambda inst, val: setattr(inst, "text_size", val))
            header_layout.add_widget(lbl)

        grid.add_widget(header_layout)

        if not sessions:
            lbl = Label(
                text="No sessions recorded.",
                font_size=16,
                font_name=EMOJI_FONT_PATH,
                color=(0.9, 0.9, 0.9, 1),
                size_hint_y=None,
                height=50,
                halign="center",
                valign="middle",
            )
            lbl.bind(size=lambda inst, val: setattr(inst, "text_size", val))
            grid.add_widget(lbl)
            conn.close()
            return

        # ===== Rows =====
        for session_id, date, duration, notes in sessions:
            notes = notes or ""
            notes_preview = _preview(notes, 120)

            cursor.execute(
                "SELECT DISTINCT joint_name FROM JointAngles WHERE session_id=?",
                (session_id,),
            )
            joints = cursor.fetchall()
            joint_names_list = [j[0] for j in joints] if joints else ["No joints recorded"]

            cursor.execute(
                "SELECT min_angle, max_angle FROM ROMs WHERE session_id=?",
                (session_id,),
            )
            rom_data = cursor.fetchone()
            min_angle = rom_data[0] if rom_data and rom_data[0] is not None else "-"
            max_angle = rom_data[1] if rom_data and rom_data[1] is not None else "-"

            for joint_name in joint_names_list:
                row_layout = ClickableRow(
                    cols=6,
                    size_hint_y=None,
                    height=40,
                    spacing=5,
                    padding=[5, 0, 5, 0],
                    full_notes=notes,
                )

                with row_layout.canvas.before:
                    Color(0.2, 0.2, 0.25, 1)
                    bg = RoundedRectangle(pos=row_layout.pos, size=row_layout.size, radius=[8])

                row_layout.bind(
                    pos=lambda inst, val, bg=bg: setattr(bg, "pos", val),
                    size=lambda inst, val, bg=bg: setattr(bg, "size", val),
                )

                row_labels = [
                    str(date),
                    f"{duration} min",
                    joint_name,
                    str(min_angle),
                    str(max_angle),
                    notes_preview,
                ]

                for i, text in enumerate(row_labels):
                    lbl = Label(
                        text=text,
                        font_size=16,
                        font_name=EMOJI_FONT_PATH,
                        color=(0.9, 0.9, 0.9, 1),
                        halign="left" if i == 5 else "center",
                        valign="middle",
                        size_hint_x=COL_WEIGHTS[i],
                        shorten=True if i == 5 else False,
                        shorten_from="right" if i == 5 else "left",
                    )
                    lbl.bind(size=lambda inst, val: setattr(inst, "text_size", val))
                    row_layout.add_widget(lbl)

                grid.add_widget(row_layout)

        conn.close()



# ---------------- Screens ----------------
import sqlite3
import arabic_reshaper
from bidi.algorithm import get_display
from kivy.uix.screenmanager import Screen


def fix_farsi(text):
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)


class MainScreen(Screen):
    current_patient_id = None
    current_session_id = None

    # اطلاعات بیمار به صورت پراپرتی
    patient_name = ""
    patient_age = ""
    patient_gender = ""

    def load_patient(self, patient_id, session_id=None):
        """بارگذاری اطلاعات بیمار از دیتابیس"""
        self.current_patient_id = patient_id
        self.current_session_id = session_id

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name, age, gender FROM Patients WHERE id=?",
            (patient_id,)
        )
        patient = cursor.fetchone()
        conn.close()

        if not patient:
            self.patient_name = "🧑 بیمار یافت نشد"
            self.patient_age = ""
            self.patient_gender = ""
        else:
            name, age, gender = patient
            self.patient_name = name
            self.patient_age = str(age)
            self.patient_gender = "male" if gender.lower() == "male" else "female"

        # بعد از بارگذاری، متن هدر را در KV به روز کن
        if hasattr(self.ids, "patient_header_label"):
            self.ids.patient_header_label.text = self.get_patient_header()

    def get_patient_header(self):
        """متد برای KV: هدر بیمار شامل ایموجی جنسیت و سن"""
        if not self.patient_name:
            return fix_farsi("🧑 بیمار یافت نشد")

        emoji = "👨" if self.patient_gender == "male" else "👩"
        return f"{emoji} {self.patient_name} | Age: {self.patient_age}"

    def go_to(self, screen_name):
        """جابجایی بین صفحات و انتقال اطلاعات بیمار/سشن"""
        target = self.manager.get_screen(screen_name)
        if hasattr(target, "current_patient_id"):
            target.current_patient_id = self.current_patient_id
        if hasattr(target, "current_session_id"):
            target.current_session_id = self.current_session_id
        self.manager.current = screen_name



# --------Left Elbow --------
import cv2
import math
import sqlite3
from kivy.clock import Clock
from kivy.properties import NumericProperty, ListProperty
from kivy.uix.screenmanager import Screen
from kivy.graphics.texture import Texture
from mediapipe import solutions as mp_solutions
import arabic_reshaper
from bidi.algorithm import get_display

mp_pose = mp_solutions.pose
pose = mp_pose.Pose(
    static_image_mode=False,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ---------- Utils ----------
def fix_farsi(text):
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)

def calculate_angle_safe(p1, p2, p3):
    if p1 is None or p2 is None or p3 is None:
        return None
    a = [p1.x - p2.x, p1.y - p2.y]
    b = [p3.x - p2.x, p3.y - p2.y]
    dot = a[0]*b[0] + a[1]*b[1]
    mag1 = math.hypot(*a)
    mag2 = math.hypot(*b)
    if mag1*mag2 == 0:
        return None
    cos_angle = max(min(dot / (mag1*mag2), 1), -1)
    return math.degrees(math.acos(cos_angle))

def draw_custom_connections(frame, lm, connections, color=(0,1,0)):
    h, w = frame.shape[:2]
    for start_idx, end_idx in connections:
        x1, y1 = int(lm[start_idx].x*w), int(lm[start_idx].y*h)
        x2, y2 = int(lm[end_idx].x*w), int(lm[end_idx].y*h)
        cv2.line(
            frame,
            (x1,y1),
            (x2,y2),
            (int(color[2]*255), int(color[1]*255), int(color[0]*255)),
            4
        )

# ---------- Screen ----------
class ElbowScreen(Screen):
    left_angle = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    # اینها از این به بعد "بازه مجاز فلکشن" محسوب می‌شن
    min_elbow_angle = NumericProperty(20)
    max_elbow_angle = NumericProperty(120)

    left_angle_queue = ListProperty([])
    max_queue_len = 10

    left_offset = NumericProperty(0)
    calibrated = False

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("🎥 Record Angles")
        self.ids.txt_elbow.text = fix_farsi("🦾 Evaluation of the left elbow joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def calibrate_offsets(self):
        if self.left_angle is not None:
            self.left_offset = self.left_angle - 90
        self.calibrated = True

    def get_smooth_angle(self, angle_queue, new_angle):
        if new_angle is None:
            return None
        angle_queue.append(new_angle)
        if len(angle_queue) > self.max_queue_len:
            angle_queue.pop(0)
        return sum(angle_queue) / len(angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.left_angle = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            self.left_angle = calculate_angle_safe(
                lm[mp_pose.PoseLandmark.LEFT_SHOULDER],
                lm[mp_pose.PoseLandmark.LEFT_ELBOW],
                lm[mp_pose.PoseLandmark.LEFT_WRIST]
            )

        # Smooth
        self.left_angle = self.get_smooth_angle(self.left_angle_queue, self.left_angle)

        # Calibrate offset
        if self.calibrated and self.left_angle is not None:
            self.left_angle -= self.left_offset

        # ===== ✅ Flexion angle (مبنای محدوده و رنگ خط) =====
        flexion_angle = (180 - self.left_angle) if self.left_angle is not None else None

        # ===== ✅ Color logic based on FLEXION =====
        if flexion_angle is not None:
            if self.min_elbow_angle <= flexion_angle <= self.max_elbow_angle:
                line_color = (0, 1, 0)   # ✅ داخل محدوده فلکشن
            else:
                line_color = (1, 0, 0)   # ❌ خارج محدوده فلکشن
        else:
            line_color = (0, 0, 0)       # زاویه نداریم

        # Draw only elbow connections with chosen color
        if results.pose_landmarks:
            left_elbow_connections = [
                (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_ELBOW),
                (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_WRIST)
            ]
            draw_custom_connections(frame, lm, left_elbow_connections, color=line_color)

        def set_val(bar, val_label, angle, name):
            if angle is None:
                bar.value = 0
                val_label.text = f"{name}: 0°"
                bar.color = (0.5, 0.5, 0.5, 1)
            else:
                bar.value = angle
                val_label.text = f"{name}: {int(angle)}°"
                # این رنگ قرمز/خاکستری هم بر اساس "همان min/max" عمل می‌کند
                bar.color = (
                    (1, 0.2, 0.2, 1)
                    if angle < self.min_elbow_angle or angle > self.max_elbow_angle
                    else (0.5, 0.5, 0.5, 1)
                )

        # Flexion bar (همان مبنای محدوده)
        set_val(
            self.ids.left_flex_bar,
            self.ids.left_flex_label,
            flexion_angle,
            "↘️ Flexion"
        )

        # Extension bar (برای نمایش؛ در محدوده/رنگ خط دخیل نیست)
        set_val(
            self.ids.left_ext_bar,
            self.ids.left_ext_label,
            self.left_angle if self.left_angle is not None else None,
            "↗️ Extension"
        )

        # Render frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

        # Big snapshot text
        if self.left_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.left_angle)}° | "
                f"Extension: {int(self.left_angle)}°"
            )

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        if self.left_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.left_angle)}° | "
                f"Extension: {int(self.left_angle)}°"
            )

        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.left_angle is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Flexion
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, left_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftElbow_flexion", 180 - self.left_angle)
        )

        # Extension
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, left_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftElbow_extension", self.left_angle)
        )

        conn.commit()
        conn.close()

    # ===== ✅ دکمه Save ROM =====
    def save_rom(self):
        if not self.current_session_id:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_elbow_angle
        max_angle = self.max_elbow_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, self.current_patient_id, "🦾 Elbow", min_angle, max_angle, rom)
        )
        conn.commit()
        conn.close()

        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def go_back(self):
        self.manager.current = "main"


# --------left Wrist --------
import cv2
import math
from kivy.clock import Clock
from kivy.properties import NumericProperty, ListProperty
from kivy.uix.screenmanager import Screen
from kivy.graphics.texture import Texture
from mediapipe import solutions as mp_solutions

mp_hands = mp_solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def vector(p1, p2):
    return [p2.x - p1.x, p2.y - p1.y]

def angle_between(v1, v2):
    dot = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1*mag2 == 0:
        return None
    cos = max(min(dot / (mag1*mag2), 1), -1)
    return math.degrees(math.acos(cos))

def smooth(buf, val, n=5):
    if val is None:
        return None
    buf.append(val)
    if len(buf) > n:
        buf.pop(0)
    return sum(buf)/len(buf)

def safe_int(v):
    return int(v) if v is not None else 0

class LeftWristScreen(Screen):
    min_angle = NumericProperty(5)
    max_angle = NumericProperty(40)

    ulnar = radial = None
    u_buf, r_buf = ListProperty([]), ListProperty([])

    current_frame = None
    _update_event = None

    def on_enter(self):
        self._update_event = Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        if self._update_event:
            self._update_event.cancel()
            self._update_event = None

    def set_min_angle(self, v):
        self.min_angle = min(v, self.max_angle - 1)

    def set_max_angle(self, v):
        self.max_angle = max(v, self.min_angle + 1)

    # ===== محاسبه زاویه مچ با سه نقطه =====
    def calculate_wrist_angle(self, wrist, forearm, mid_hand):
        if wrist is None or forearm is None or mid_hand is None:
            return None
        v1 = vector(forearm, wrist)
        v2 = vector(wrist, mid_hand)
        angle = angle_between(v1, v2)
        if angle is None:
            return None
        # حالت آناتومیک: زاویه صفر وقتی دست صاف است
        return angle - 180  # اگر لازم شد مثبتش کنید با توجه به جهت

    # ===== Main Loop =====
    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        self.ulnar = self.radial = None

        if results.multi_hand_landmarks:
            lm = results.multi_hand_landmarks[0].landmark

            ulnar_angle = self.calculate_wrist_angle(
                lm[mp_hands.HandLandmark.WRIST],
                lm[mp_hands.HandLandmark.INDEX_FINGER_MCP],
                lm[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
            )

            radial_angle = 90 - ulnar_angle if ulnar_angle is not None else None

            self.ulnar = smooth(self.u_buf, ulnar_angle)
            self.radial = smooth(self.r_buf, radial_angle)

            h, w = frame.shape[:2]
            def to_px(p): return int(p.x*w), int(p.y*h)
            if self.ulnar is not None:
                color = (0,255,0) if self.min_angle <= self.ulnar <= self.max_angle else (0,0,255)
                cv2.line(frame, to_px(lm[mp_hands.HandLandmark.WRIST]), to_px(lm[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]), color, 3)

        # آپدیت تصویر
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

        # ProgressBar ها
        if hasattr(self.ids, "ulnar_bar"):
            self.update_bar(self.ids.ulnar_bar, self.ulnar)
        if hasattr(self.ids, "radial_bar"):
            self.update_bar(self.ids.radial_bar, self.radial)

        # Labels با ایموجی
        if hasattr(self.ids, "ulnar_label"):
            self.ids.ulnar_label.text = f"↖️ Ulnar Deviation L: {safe_int(self.ulnar)}°"
            self.ids.ulnar_label.font_name = "default_emoji_font"
        if hasattr(self.ids, "radial_label"):
            self.ids.radial_label.text = f"↗️ Radial Deviation L: {safe_int(self.radial)}°"
            self.ids.radial_label.font_name = "default_emoji_font"
        if hasattr(self.ids, "snapshot_angle_big"):
            self.ids.snapshot_angle_big.text = f"🖐️ Ulnar: {safe_int(self.ulnar)}° | Radial: {safe_int(self.radial)}°"
            self.ids.snapshot_angle_big.font_name = "default_emoji_font"

    # ===== ProgressBar =====
    def update_bar(self, bar, angle):
        if angle is None:
            bar.value = 0
            bar.color = (1,0.2,0.2,1)
            return
        bar.value = angle
        bar.color = (0.2,0.8,0.3,1) if self.min_angle <= angle <= self.max_angle else (1,0.2,0.2,1)

    # ===== Capture =====
    def capture_image(self):
        if self.current_frame is None:
            return
        buf = cv2.flip(self.current_frame, 0).tobytes()
        tex = Texture.create(size=(self.current_frame.shape[1], self.current_frame.shape[0]), colorfmt='bgr')
        tex.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = tex
        if hasattr(self.ids, "snapshot_angle_big"):
            self.ids.snapshot_angle_big.text = f"🖐️ Ulnar: {safe_int(self.ulnar)}° | Radial: {safe_int(self.radial)}°"
            self.ids.snapshot_angle_big.font_name = "default_emoji_font"

    def go_back(self):
        self.manager.current = "main"

#---------Right Wrist____import cv2
import cv2
import math
from kivy.clock import Clock
from kivy.properties import NumericProperty, ListProperty
from kivy.uix.screenmanager import Screen
from kivy.graphics.texture import Texture
from mediapipe import solutions as mp_solutions

mp_hands = mp_solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def vector(p1, p2):
    return [p2.x - p1.x, p2.y - p1.y]

def angle_between(v1, v2):
    dot = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1*mag2 == 0:
        return None
    cos = max(min(dot / (mag1*mag2), 1), -1)
    return math.degrees(math.acos(cos))

def safe_int(v):
    return int(v) if v is not None else 0

def smooth(buf, val, n=5):
    if val is None:
        return None
    buf.append(val)
    if len(buf) > n:
        buf.pop(0)
    return sum(buf)/len(buf)

class RightWristScreen(Screen):
    min_angle = NumericProperty(5)
    max_angle = NumericProperty(40)

    ulnar = radial = None
    u_buf, r_buf = ListProperty([]), ListProperty([])

    current_frame = None

    def on_enter(self):
        Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        Clock.unschedule(self.update)

    # Calculate Deviation
    def classify_deviation(self, wrist, index_mcp, pinky_mcp):
        if wrist is None or index_mcp is None or pinky_mcp is None:
            return None, None
        baseline = vector(wrist, index_mcp)
        lateral = vector(wrist, pinky_mcp)
        angle = angle_between(baseline, lateral)
        if angle is None:
            return None, None
        ulnar = max(0, min(90, angle))
        radial = 90 - ulnar
        return ulnar, radial

    # Main Update Loop
    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        self.ulnar = self.radial = None

        if results.multi_hand_landmarks:
            lm = results.multi_hand_landmarks[0].landmark
            ulnar, radial = self.classify_deviation(
                lm[mp_hands.HandLandmark.WRIST],
                lm[mp_hands.HandLandmark.INDEX_FINGER_MCP],
                lm[mp_hands.HandLandmark.PINKY_MCP]
            )
            self.ulnar = smooth(self.u_buf, ulnar)
            self.radial = smooth(self.r_buf, radial)

            # رسم خط Wrist → Pinky
            h, w = frame.shape[:2]
            def to_px(p): return int(p.x*w), int(p.y*h)
            color = (0,255,0) if self.min_angle <= self.ulnar <= self.max_angle else (0,0,255)
            cv2.line(frame, to_px(lm[mp_hands.HandLandmark.WRIST]), to_px(lm[mp_hands.HandLandmark.PINKY_MCP]), color, 3)

        # آپدیت تصویر
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

        # ProgressBar ها
        def set_val(bar, angle):
            if angle is None:
                bar.value = 0
            else:
                bar.value = angle
        set_val(self.ids.ulnar_bar, self.ulnar)
        set_val(self.ids.radial_bar, self.radial)

        # Labels با ایموجی
        if hasattr(self.ids, "ulnar_label"):
            self.ids.ulnar_label.text = f"↖️ Ulnar Deviation R: {safe_int(self.ulnar)}°"
        if hasattr(self.ids, "radial_label"):
            self.ids.radial_label.text = f"↗️ Radial Deviation R: {safe_int(self.radial)}°"
        if hasattr(self.ids, "snapshot_angle_big"):
            self.ids.snapshot_angle_big.text = f"↖️ Ulnar: {safe_int(self.ulnar)}° | ↗️ Radial: {safe_int(self.radial)}°"

    # Capture
    def capture_image(self):
        if self.current_frame is None:
            return
        buf = cv2.flip(self.current_frame, 0).tobytes()
        tex = Texture.create(size=(self.current_frame.shape[1], self.current_frame.shape[0]), colorfmt='bgr')
        tex.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = tex
        if hasattr(self.ids, "snapshot_angle_big"):
            self.ids.snapshot_angle_big.text = f"📸 ↖️ Ulnar: {safe_int(self.ulnar)}° | ↗️ Radial: {safe_int(self.radial)}°"

    # Back
    def go_back(self):
        self.manager.current = "main"
#__________Right Elbow__________________
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, ListProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import sqlite3

class RightElbowScreen(Screen):
    right_angle = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    min_elbow_angle = NumericProperty(20)
    max_elbow_angle = NumericProperty(120)

    right_angle_queue = ListProperty([])
    max_queue_len = 10

    right_offset = NumericProperty(0)
    calibrated = False

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("🎥 Record Angles")
        self.ids.txt_elbow.text = fix_farsi("🦾 Evaluation of the right elbow joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1 / 30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def calibrate_offsets(self):
        if self.right_angle is not None:
            self.right_offset = self.right_angle - 90
        self.calibrated = True

    def get_smooth_angle(self, angle_queue, new_angle):
        if new_angle is None:
            return None
        angle_queue.append(new_angle)
        if len(angle_queue) > self.max_queue_len:
            angle_queue.pop(0)
        return sum(angle_queue) / len(angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.right_angle = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            self.right_angle = calculate_angle_safe(
                lm[mp_pose.PoseLandmark.RIGHT_SHOULDER],
                lm[mp_pose.PoseLandmark.RIGHT_ELBOW],
                lm[mp_pose.PoseLandmark.RIGHT_WRIST]
            )

        # Smooth
        self.right_angle = self.get_smooth_angle(
            self.right_angle_queue,
            self.right_angle
        )

        # Calibrate offset
        if self.calibrated and self.right_angle is not None:
            self.right_angle -= self.right_offset

        # ===== ✅ Color logic based on FLEXION =====
        # Flexion is (180 - extension_angle)
        flexion_angle = (180 - self.right_angle) if self.right_angle is not None else None

        if flexion_angle is not None:
            if self.min_elbow_angle <= flexion_angle <= self.max_elbow_angle:
                line_color = (0, 1, 0)   # green (in range)
            else:
                line_color = (1, 0, 0)   # red (out of range)
        else:
            line_color = (0, 0, 0)       # black (no angle)

        # Draw only right elbow connections with the chosen color
        if results.pose_landmarks:
            right_elbow_connections = [
                (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_ELBOW),
                (mp_pose.PoseLandmark.RIGHT_ELBOW, mp_pose.PoseLandmark.RIGHT_WRIST)
            ]
            draw_custom_connections(frame, lm, right_elbow_connections, color=line_color)

        def set_val(bar, val_label, angle, name):
            if angle is None:
                bar.value = 0
                val_label.text = f"{name}: 0°"
                bar.color = (0.5, 0.5, 0.5, 1)
            else:
                bar.value = angle
                val_label.text = f"{name}: {int(angle)}°"
                bar.color = (
                    (1, 0.2, 0.2, 1)
                    if angle < self.min_elbow_angle or angle > self.max_elbow_angle
                    else (0.5, 0.5, 0.5, 1)
                )

        # Flexion bar (uses flexion_angle)
        set_val(
            self.ids.right_flex_bar,
            self.ids.right_flex_label,
            flexion_angle,
            "↘️ Flexion"
        )

        # Extension bar (uses right_angle)
        set_val(
            self.ids.right_ext_bar,
            self.ids.right_ext_label,
            self.right_angle if self.right_angle is not None else None,
            "↗️ Extension"
        )

        # Render camera frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

        # Big snapshot text
        if self.right_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.right_angle)}° | "
                f"Extension: {int(self.right_angle)}°"
            )

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        if self.right_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.right_angle)}° | "
                f"Extension: {int(self.right_angle)}°"
            )

        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.right_angle is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Flexion
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightElbow_flexion", 180 - self.right_angle)
        )

        # Extension
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightElbow_extension", self.right_angle)
        )

        conn.commit()
        conn.close()

    # ===== ✅ Save ROM (مثل آرنج چپ) =====
    def save_rom(self):
        if not self.current_session_id:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_elbow_angle
        max_angle = self.max_elbow_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs
            (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                self.current_session_id,
                self.current_patient_id,
                "🦾 Right Elbow",
                min_angle,
                max_angle,
                rom
            )
        )
        conn.commit()
        conn.close()

        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def go_back(self):
        self.manager.current = "main"

# -------- Right Knee --------
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, ListProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import sqlite3

class RightKneeScreen(Screen):
    right_angle = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    # از این به بعد: بازه مجاز فلکشن
    min_knee_angle = NumericProperty(0)
    max_knee_angle = NumericProperty(180)

    right_angle_queue = ListProperty([])
    max_queue_len = 10

    right_offset = NumericProperty(0)
    calibrated = False

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("🎥 Record Angles")
        self.ids.txt_knee.text = fix_farsi("🦵 Evaluation of the right knee joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1 / 30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def calibrate_offsets(self):
        if self.right_angle is not None:
            self.right_offset = self.right_angle - 180
        self.calibrated = True

    def get_smooth_angle(self, angle_queue, new_angle):
        if new_angle is None:
            return None
        angle_queue.append(new_angle)
        if len(angle_queue) > self.max_queue_len:
            angle_queue.pop(0)
        return sum(angle_queue) / len(angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.right_angle = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            self.right_angle = calculate_angle_safe(
                lm[mp_pose.PoseLandmark.RIGHT_HIP],
                lm[mp_pose.PoseLandmark.RIGHT_KNEE],
                lm[mp_pose.PoseLandmark.RIGHT_ANKLE]
            )

        # Smooth
        self.right_angle = self.get_smooth_angle(
            self.right_angle_queue,
            self.right_angle
        )

        # Calibrate offset
        if self.calibrated and self.right_angle is not None:
            self.right_angle -= self.right_offset

        # ===== ✅ Flexion angle (مبنای محدوده و رنگ خط) =====
        flexion_angle = (180 - self.right_angle) if self.right_angle is not None else None

        # ===== ✅ Color logic based on FLEXION =====
        if flexion_angle is not None:
            if self.min_knee_angle <= flexion_angle <= self.max_knee_angle:
                line_color = (0, 1, 0)   # داخل محدوده فلکشن
            else:
                line_color = (1, 0, 0)   # خارج محدوده فلکشن
        else:
            line_color = (0, 0, 0)       # زاویه نداریم

        # Draw knee connections
        if results.pose_landmarks:
            right_knee_connections = [
                (mp_pose.PoseLandmark.RIGHT_HIP, mp_pose.PoseLandmark.RIGHT_KNEE),
                (mp_pose.PoseLandmark.RIGHT_KNEE, mp_pose.PoseLandmark.RIGHT_ANKLE)
            ]
            draw_custom_connections(frame, lm, right_knee_connections, color=line_color)

        def set_val(bar, val_label, angle, name):
            if angle is None:
                bar.value = 0
                val_label.text = f"{name}: 0°"
                bar.color = (0.5, 0.5, 0.5, 1)
            else:
                bar.value = angle
                val_label.text = f"{name}: {int(angle)}°"
                bar.color = (
                    (1, 0.2, 0.2, 1)
                    if angle < self.min_knee_angle or angle > self.max_knee_angle
                    else (0.5, 0.5, 0.5, 1)
                )

        # Flexion bar
        set_val(
            self.ids.right_knee_flex_bar,
            self.ids.right_knee_flex_label,
            flexion_angle,
            "↘️ Flexion"
        )

        # Extension bar
        set_val(
            self.ids.right_knee_ext_bar,
            self.ids.right_knee_ext_label,
            self.right_angle if self.right_angle is not None else None,
            "↗️ Extension"
        )

        # Render frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

        # Big snapshot text
        if self.right_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.right_angle)}° | "
                f"Extension: {int(self.right_angle)}°"
            )

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        if self.right_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.right_angle)}° | "
                f"Extension: {int(self.right_angle)}°"
            )

        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.right_angle is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Flexion
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightKnee_flexion", 180 - self.right_angle)
        )

        # Extension
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightKnee_extension", self.right_angle)
        )

        conn.commit()
        conn.close()

    def save_rom(self):
        if not self.current_session_id:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_knee_angle
        max_angle = self.max_knee_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs
            (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                self.current_session_id,
                self.current_patient_id,
                "🦵 Right Knee",
                min_angle,
                max_angle,
                rom
            )
        )
        conn.commit()
        conn.close()

        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def go_back(self):
        self.manager.current = "main"

#--------Left Knee_______
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, ListProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import sqlite3

class LeftKneeScreen(Screen):
    left_angle = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    # از این به بعد: بازه مجاز فلکشن
    min_knee_angle = NumericProperty(0)
    max_knee_angle = NumericProperty(180)

    left_angle_queue = ListProperty([])
    max_queue_len = 10

    left_offset = NumericProperty(0)
    calibrated = False

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("🎥 Record Angles")
        self.ids.txt_knee.text = fix_farsi("🦵 Evaluation of the left knee joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1 / 30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def calibrate_offsets(self):
        if self.left_angle is not None:
            self.left_offset = self.left_angle - 180
        self.calibrated = True

    def get_smooth_angle(self, angle_queue, new_angle):
        if new_angle is None:
            return None
        angle_queue.append(new_angle)
        if len(angle_queue) > self.max_queue_len:
            angle_queue.pop(0)
        return sum(angle_queue) / len(angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.left_angle = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            self.left_angle = calculate_angle_safe(
                lm[mp_pose.PoseLandmark.LEFT_HIP],
                lm[mp_pose.PoseLandmark.LEFT_KNEE],
                lm[mp_pose.PoseLandmark.LEFT_ANKLE]
            )

        # Smooth
        self.left_angle = self.get_smooth_angle(
            self.left_angle_queue,
            self.left_angle
        )

        # Calibrate offset
        if self.calibrated and self.left_angle is not None:
            self.left_angle -= self.left_offset

        # ===== ✅ Flexion angle (مبنای محدوده و رنگ خط) =====
        flexion_angle = (180 - self.left_angle) if self.left_angle is not None else None

        # ===== ✅ Color logic based on FLEXION =====
        if flexion_angle is not None:
            if self.min_knee_angle <= flexion_angle <= self.max_knee_angle:
                line_color = (0, 1, 0)   # داخل محدوده فلکشن
            else:
                line_color = (1, 0, 0)   # خارج محدوده فلکشن
        else:
            line_color = (0, 0, 0)       # زاویه نداریم

        # Draw knee connections
        if results.pose_landmarks:
            left_knee_connections = [
                (mp_pose.PoseLandmark.LEFT_HIP, mp_pose.PoseLandmark.LEFT_KNEE),
                (mp_pose.PoseLandmark.LEFT_KNEE, mp_pose.PoseLandmark.LEFT_ANKLE)
            ]
            draw_custom_connections(frame, lm, left_knee_connections, color=line_color)

        def set_val(bar, val_label, angle, name):
            if angle is None:
                bar.value = 0
                val_label.text = f"{name}: 0°"
                bar.color = (0.5, 0.5, 0.5, 1)
            else:
                bar.value = angle
                val_label.text = f"{name}: {int(angle)}°"
                bar.color = (
                    (1, 0.2, 0.2, 1)
                    if angle < self.min_knee_angle or angle > self.max_knee_angle
                    else (0.5, 0.5, 0.5, 1)
                )

        # Flexion bar
        set_val(
            self.ids.left_knee_flex_bar,
            self.ids.left_knee_flex_label,
            flexion_angle,
            "↘️ Flexion"
        )

        # Extension bar
        set_val(
            self.ids.left_knee_ext_bar,
            self.ids.left_knee_ext_label,
            self.left_angle if self.left_angle is not None else None,
            "↗️ Extension"
        )

        # Render frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

        # Big snapshot text
        if self.left_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.left_angle)}° | "
                f"Extension: {int(self.left_angle)}°"
            )

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        if self.left_angle is not None:
            self.ids.snapshot_angle_big.text = (
                f"📐 Flexion: {int(180 - self.left_angle)}° | "
                f"Extension: {int(self.left_angle)}°"
            )

        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.left_angle is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Flexion
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftKnee_flexion", 180 - self.left_angle)
        )

        # Extension
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftKnee_extension", self.left_angle)
        )

        conn.commit()
        conn.close()

    def save_rom(self):
        if not self.current_session_id:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_knee_angle
        max_angle = self.max_knee_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs
            (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                self.current_session_id,
                self.current_patient_id,
                "🦵 Left Knee",
                min_angle,
                max_angle,
                rom
            )
        )
        conn.commit()
        conn.close()

        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def go_back(self):
        self.manager.current = "main"

# -------- Left Ankle --------
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture

import cv2
import sqlite3
import math
import arabic_reshaper
from bidi.algorithm import get_display

# ---------- ابزار فارسی ----------
def fix_farsi(text):
    reshaped = arabic_reshaper.reshape(str(text))
    return get_display(reshaped)

# ❗ اینا باید مثل بقیه اسکرین‌هات از قبل تعریف شده باشن:
# cap        -> cv2.VideoCapture
# pose       -> mp_pose.Pose(...)
# mp_pose
# calculate_angle_safe
# draw_custom_connections


class LeftAnkleScreen(Screen):
    neutral_angle = None
    current_angle = None
    dorsi_angle = None
    plantar_angle = None
    current_frame = None
    current_session_id = None

    # محدوده نرمال مچ پا
    min_ankle_angle = NumericProperty(-45)   # plantar
    max_ankle_angle = NumericProperty(20)    # dorsi

    def on_enter(self):
        Clock.schedule_interval(self.update, 1 / 30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.dorsi_angle = None
        self.plantar_angle = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            raw_angle = calculate_angle_safe(
                lm[mp_pose.PoseLandmark.LEFT_KNEE],
                lm[mp_pose.PoseLandmark.LEFT_ANKLE],
                lm[mp_pose.PoseLandmark.LEFT_FOOT_INDEX]
            )

            if raw_angle is not None:
                # کالیبراسیون سبک
                if self.neutral_angle is None:
                    self.neutral_angle = raw_angle

                self.current_angle = raw_angle - self.neutral_angle

                if self.current_angle >= 0:
                    self.dorsi_angle = int(self.current_angle)
                    self.plantar_angle = 0
                else:
                    self.plantar_angle = int(abs(self.current_angle))
                    self.dorsi_angle = 0

            # رنگ‌بندی
            if self.current_angle is not None and \
               self.min_ankle_angle <= self.current_angle <= self.max_ankle_angle:
                line_color = (0, 1, 0)
            else:
                line_color = (1, 0, 0)

            left_connections = [
                (mp_pose.PoseLandmark.LEFT_KNEE, mp_pose.PoseLandmark.LEFT_ANKLE),
                (mp_pose.PoseLandmark.LEFT_ANKLE, mp_pose.PoseLandmark.LEFT_FOOT_INDEX),
            ]
            draw_custom_connections(frame, lm, left_connections, color=line_color)

        self.update_ui()
        self.update_camera(frame)

    def update_ui(self):
        d = self.dorsi_angle if self.dorsi_angle is not None else "-"
        p = self.plantar_angle if self.plantar_angle is not None else "-"

        self.ids.left_ankle_dorsi_label.text = fix_farsi(f"دورسی فلکشن چپ: {d}°")
        self.ids.left_ankle_plantar_label.text = fix_farsi(f"پلانتار فلکشن چپ: {p}°")

        self.ids.left_ankle_dorsi_bar.value = d if isinstance(d, int) else 0
        self.ids.left_ankle_plantar_bar.value = p if isinstance(p, int) else 0

        if isinstance(d, int) or isinstance(p, int):
            self.ids.snapshot_angle_label.text = fix_farsi(
                f"دورسی: {d}° | پلانتار: {p}°"
            )
        else:
            self.ids.snapshot_angle_label.text = "-"

    def update_camera(self, frame):
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.current_angle is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, left_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftAnkle", self.current_angle)
        )
        conn.commit()
        conn.close()

    def reset_neutral(self):
        self.neutral_angle = None

    def go_back(self):
        self.manager.current = "main"


# -------- Shoulder --------
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import sqlite3
import math
import arabic_reshaper
from bidi.algorithm import get_display
from mediapipe import solutions as mp_solutions

mp_pose = mp_solutions.pose
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# ---------- Utils ----------
def fix_farsi(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

def vector(p1, p2):
    return [p2.x - p1.x, p2.y - p1.y]

def angle_between(v1, v2):
    dot = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1 * mag2 == 0:
        return None
    cos = max(min(dot / (mag1 * mag2), 1), -1)
    return math.degrees(math.acos(cos))

def calculate_shoulder_angle(shoulder, elbow, hip):
    if not shoulder or not elbow or not hip:
        return None
    trunk = vector(shoulder, hip)
    arm = vector(shoulder, elbow)
    return angle_between(trunk, arm)

def draw_custom_connections(frame, lm, connections, color=(0,1,0)):
    h, w = frame.shape[:2]
    for start, end in connections:
        p1 = lm[start]
        p2 = lm[end]
        cv2.line(frame, (int(p1.x*w), int(p1.y*h)), (int(p2.x*w), int(p2.y*h)), tuple([int(c*255) for c in color]), 4)

def get_db_path(name):
    # مسیر دیتابیس خودت رو مشخص کن
    return name

# ---------- Screen ----------
class ShoulderAbAdRightScreen(Screen):
    right_abd = None
    right_add = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    min_angle = NumericProperty(0)
    max_angle = NumericProperty(180)

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("📸 Record Angles")
        self.ids.txt_shoulder.text = fix_farsi("🏋️‍♂️ Evaluation of the Right Shoulder joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def get_smooth_angle(self, angle_queue, new_angle, max_len=10):
        if not hasattr(self, "_angle_queue"):
            self._angle_queue = []
        if new_angle is None:
            return None
        self._angle_queue.append(new_angle)
        if len(self._angle_queue) > max_len:
            self._angle_queue.pop(0)
        return sum(self._angle_queue)/len(self._angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.right_abd = None
        self.right_add = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            angle = calculate_shoulder_angle(
                lm[mp_pose.PoseLandmark.RIGHT_SHOULDER],
                lm[mp_pose.PoseLandmark.RIGHT_ELBOW],
                lm[mp_pose.PoseLandmark.RIGHT_HIP]
            )
            angle = self.get_smooth_angle([], angle)
            if angle is not None:
                self.right_abd = int(angle)
                self.right_add = int(180 - angle)

            # رنگ خطوط
            line_color = (0,1,0) if self.right_abd is None or (self.min_angle <= self.right_abd <= self.max_angle) else (1,0,0)

            # فقط شانه راست
            right_connections = [
                (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_ELBOW),
                (mp_pose.PoseLandmark.RIGHT_ELBOW, mp_pose.PoseLandmark.RIGHT_WRIST)
            ]
            draw_custom_connections(frame, lm, right_connections, color=line_color)

        self.update_ui()
        self.update_camera(frame)

    def update_ui(self):
        abd = self.right_abd if self.right_abd is not None else "-"
        add = self.right_add if self.right_add is not None else "-"

        self.ids.right_abd_label.text = fix_farsi(f"↖️ Abduction: {abd}°")
        self.ids.right_add_label.text = fix_farsi(f"↘️ Adduction: {add}°")

        self.ids.right_abd_bar.value = abd if isinstance(abd,int) else 0
        self.ids.right_add_bar.value = add if isinstance(add,int) else 0

        if isinstance(abd,int) and isinstance(add,int):
            self.ids.snapshot_angle_label.text = fix_farsi(f"📐 Abduction: {abd}° | Adduction: {add}°")
        else:
            self.ids.snapshot_angle_label.text = "-"

    def update_camera(self, frame):
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        abd = self.right_abd if self.right_abd else "-"
        add = self.right_add if self.right_add else "-"

        self.ids.snapshot_angle_label.text = fix_farsi(f"↖️ Abduction: {abd}° | ↘️ Adduction: {add}°")
        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.right_abd is None or self.right_add is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightShoulder_Abduction", self.right_abd)
        )

        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightShoulder_Adduction", self.right_add)
        )

        conn.commit()
        conn.close()

    # ===== Save ROM =====
    def save_rom(self):
        if self.current_session_id is None:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_angle
        max_angle = self.max_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs
            (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                self.current_session_id,
                self.current_patient_id,
                "Right Shoulder",
                min_angle,
                max_angle,
                rom
            )
        )
        conn.commit()
        conn.close()
        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def set_min_angle(self, val):
        self.min_angle = val

    def set_max_angle(self, val):
        self.max_angle = val

    def go_back(self):
        self.manager.current = "main"
#--------------shoulder abd ______________
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import sqlite3
import math
import arabic_reshaper
from bidi.algorithm import get_display
from mediapipe import solutions as mp_solutions

mp_pose = mp_solutions.pose
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# ---------- Utils ----------
def fix_farsi(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

def vector(p1, p2):
    return [p2.x - p1.x, p2.y - p1.y]

def angle_between(v1, v2):
    dot = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1 * mag2 == 0:
        return None
    cos = max(min(dot / (mag1 * mag2), 1), -1)
    return math.degrees(math.acos(cos))

def calculate_shoulder_angle(shoulder, elbow, hip):
    if not shoulder or not elbow or not hip:
        return None
    trunk = vector(shoulder, hip)
    arm = vector(shoulder, elbow)
    return angle_between(trunk, arm)

def draw_custom_connections(frame, lm, connections, color=(0,1,0)):
    h, w = frame.shape[:2]
    for start, end in connections:
        p1 = lm[start]
        p2 = lm[end]
        cv2.line(frame, (int(p1.x*w), int(p1.y*h)), (int(p2.x*w), int(p2.y*h)), tuple([int(c*255) for c in color]), 4)

def get_db_path(name):
    # مسیر دیتابیس خودت را مشخص کن
    return name

# ---------- Screen ----------
class ShoulderAbAdScreen(Screen):
    left_abd = None
    left_add = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    min_angle = NumericProperty(0)
    max_angle = NumericProperty(180)

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("📸 Record Angles")
        self.ids.txt_shoulder.text = fix_farsi("🏋️‍♂️ Evaluation of the Left Shoulder joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def get_smooth_angle(self, angle_queue, new_angle, max_len=10):
        if not hasattr(self, "_angle_queue"):
            self._angle_queue = []
        if new_angle is None:
            return None
        self._angle_queue.append(new_angle)
        if len(self._angle_queue) > max_len:
            self._angle_queue.pop(0)
        return sum(self._angle_queue)/len(self._angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.left_abd = None
        self.left_add = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            angle = calculate_shoulder_angle(
                lm[mp_pose.PoseLandmark.LEFT_SHOULDER],
                lm[mp_pose.PoseLandmark.LEFT_ELBOW],
                lm[mp_pose.PoseLandmark.LEFT_HIP]
            )
            angle = self.get_smooth_angle([], angle)
            if angle is not None:
                self.left_abd = int(angle)
                self.left_add = int(180 - angle)

            line_color = (0,1,0) if self.left_abd is None or (self.min_angle <= self.left_abd <= self.max_angle) else (1,0,0)

            left_connections = [
                (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_ELBOW),
                (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_WRIST)
            ]
            draw_custom_connections(frame, lm, left_connections, color=line_color)

        self.update_ui()
        self.update_camera(frame)

    def update_ui(self):
        abd = self.left_abd if self.left_abd is not None else "-"
        add = self.left_add if self.left_add is not None else "-"

        self.ids.left_abd_label.text = fix_farsi(f"↗️ Abduction: {abd}°")
        self.ids.left_add_label.text = fix_farsi(f"↘️ Adduction: {add}°")

        self.ids.left_abd_bar.value = abd if isinstance(abd,int) else 0
        self.ids.left_add_bar.value = add if isinstance(add,int) else 0

        if isinstance(abd,int) and isinstance(add,int):
            self.ids.snapshot_angle_label.text = fix_farsi(f"📐 Abduction: {abd}° | Adduction: {add}°")
        else:
            self.ids.snapshot_angle_label.text = "-"

    def update_camera(self, frame):
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        abd = self.left_abd if self.left_abd else "-"
        add = self.left_add if self.left_add else "-"

        self.ids.snapshot_angle_label.text = fix_farsi(f"↗️ Abduction: {abd}° | ↘️ Adduction: {add}°")
        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.left_abd is None or self.left_add is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, left_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftShoulder_Abduction", self.left_abd)
        )

        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, left_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftShoulder_Adduction", self.left_add)
        )

        conn.commit()
        conn.close()

    # ===== Save ROM =====
    def save_rom(self):
        if self.current_session_id is None:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_angle
        max_angle = self.max_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs
            (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                self.current_session_id,
                self.current_patient_id,
                "Left Shoulder",
                min_angle,
                max_angle,
                rom
            )
        )
        conn.commit()
        conn.close()
        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def set_min_angle(self, val):
        self.min_angle = val

    def set_max_angle(self, val):
        self.max_angle = val

    def go_back(self):
        self.manager.current = "main"


# ---------------- Finger ----------------
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

def fix_farsi(text):
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)

def calculate_angle_safe(a, b, c):
    # محاسبه زاویه بین سه نقطه
    import math
    try:
        ba = (a.x - b.x, a.y - b.y)
        bc = (c.x - b.x, c.y - b.y)
        dot = ba[0]*bc[0] + ba[1]*bc[1]
        mag_ba = math.sqrt(ba[0]**2 + ba[1]**2)
        mag_bc = math.sqrt(bc[0]**2 + bc[1]**2)
        angle = math.acos(dot / (mag_ba*mag_bc))
        return math.degrees(angle)
    except:
        return None

class FingersScreen(Screen):
    left_angles = [None]*5
    right_angles = [None]*5
    current_frame = None
    current_session_id = None
    current_patient_id = None

    def on_enter(self):
        self.hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
        Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        Clock.unschedule(self.update)
        self.hands.close()

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)

        self.left_angles = [None]*5
        self.right_angles = [None]*5

        if results.multi_hand_landmarks:
            for hand_landmarks, hand_handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                is_left = hand_handedness.classification[0].label == 'Left'
                # محاسبه زاویه هر انگشت (فقط مثال: مفصل پایه، میانه، نوک)
                fingers_indices = [
                    [mp_hands.HandLandmark.WRIST, mp_hands.HandLandmark.THUMB_CMC, mp_hands.HandLandmark.THUMB_TIP],
                    [mp_hands.HandLandmark.WRIST, mp_hands.HandLandmark.INDEX_FINGER_MCP, mp_hands.HandLandmark.INDEX_FINGER_TIP],
                    [mp_hands.HandLandmark.WRIST, mp_hands.HandLandmark.MIDDLE_FINGER_MCP, mp_hands.HandLandmark.MIDDLE_FINGER_TIP],
                    [mp_hands.HandLandmark.WRIST, mp_hands.HandLandmark.RING_FINGER_MCP, mp_hands.HandLandmark.RING_FINGER_TIP],
                    [mp_hands.HandLandmark.WRIST, mp_hands.HandLandmark.PINKY_MCP, mp_hands.HandLandmark.PINKY_TIP]
                ]
                for i, idx in enumerate(fingers_indices):
                    angle = calculate_angle_safe(hand_landmarks.landmark[idx[0]],
                                                 hand_landmarks.landmark[idx[1]],
                                                 hand_landmarks.landmark[idx[2]])
                    if is_left:
                        self.left_angles[i] = angle
                    else:
                        self.right_angles[i] = angle

                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        # آپدیت لیبل و پروگرس بارها
        finger_names = [
            "🖐️ Thumb",
            "☝️ Index",
            "🖕 Middle",
            "💍 Ring",
            "🤙 Pinky"
        ]

        for i in range(5):
            left_text = int(self.left_angles[i]) if self.left_angles[i] is not None else "-"
            right_text = int(self.right_angles[i]) if self.right_angles[i] is not None else "-"

            getattr(self.ids, f"left_finger{i + 1}_label").text = fix_farsi(
                f"👈 {finger_names[i]}: {left_text}°"
            )
            getattr(self.ids, f"left_finger{i + 1}_bar").value = self.left_angles[i] or 0

            getattr(self.ids, f"right_finger{i + 1}_label").text = fix_farsi(
                f"👉 {finger_names[i]}: {right_text}°"
            )
            getattr(self.ids, f"right_finger{i + 1}_bar").value = self.right_angles[i] or 0

        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

    def capture_image(self):
        if self.current_frame is None:
            return
        self.ids.snapshot_img.texture = self.ids.cam_feed.texture
        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None:
            print("خطا: session_id تنظیم نشده")
            return
        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        for i in range(5):
            cursor.execute("""
                INSERT INTO JointAngles (session_id, joint_name, left_angle, right_angle, timestamp)
                VALUES (?, ?, ?, ?, datetime('now'))
            """, (self.current_session_id, f"Finger{i+1}", self.left_angles[i], self.right_angles[i]))
        conn.commit()
        conn.close()

    def go_back(self):
        self.manager.current = "main"

#------------------Neck-------------------
import cv2
import math
import sqlite3
from datetime import datetime
from kivy.clock import Clock
from kivy.properties import NumericProperty
from kivy.uix.screenmanager import Screen
from kivy.graphics.texture import Texture
from mediapipe import solutions as mp_solutions

mp_pose = mp_solutions.pose
pose = mp_pose.Pose(
    static_image_mode=False,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def safe_int(v):
    return int(v) if v is not None else 0

def smooth(buf, val, n=5):
    if val is None:
        return None
    buf.append(val)
    if len(buf) > n:
        buf.pop(0)
    return sum(buf) / len(buf)

class NeckLateralFlexionScreen(Screen):
    min_angle = NumericProperty(10)
    max_angle = NumericProperty(45)

    lateral_right = None
    lateral_left = None
    right_buf = []
    left_buf = []

    neutral_angle = 0
    calibrated = False

    texture = None
    current_frame = None
    last_lm = None

    current_session_id = None
    current_patient_id = None

    def on_enter(self):
        Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def set_min_angle(self, v):
        self.min_angle = min(v, self.max_angle - 1)

    def set_max_angle(self, v):
        self.max_angle = max(v, self.min_angle + 1)

    # ===== Calibrate Neutral =====
    def calibrate_neutral(self, nose, ls, rs):
        if nose is None or ls is None or rs is None:
            return
        neck_x = (ls.x + rs.x)/2
        neck_y = (ls.y + rs.y)/2
        dx = (nose.x - neck_x)
        dy = (nose.y - neck_y)
        self.neutral_angle = math.degrees(math.atan2(dy, dx))
        self.calibrated = True
        print("Neutral calibrated:", self.neutral_angle)

    def calibrate_neutral_button(self):
        if not self.last_lm:
            return
        lm = self.last_lm
        self.calibrate_neutral(
            lm[mp_pose.PoseLandmark.NOSE],
            lm[mp_pose.PoseLandmark.LEFT_SHOULDER],
            lm[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        )

    # ===== Calculate Lateral Flexion =====
    def calculate_lateral_flexion(self, nose, ls, rs, frame_width, frame_height):
        if nose is None or ls is None or rs is None or not self.calibrated:
            return 0, 0

        neck_x = (ls.x + rs.x)/2
        neck_y = (ls.y + rs.y)/2

        dx = (nose.x - neck_x) * frame_width
        dy = (nose.y - neck_y) * frame_height

        angle = math.degrees(math.atan2(dy, dx))
        delta = angle - self.neutral_angle

        lateral_right = max(0, delta)
        lateral_left  = max(0, -delta)

        return lateral_right, lateral_left

    # ===== Main Loop =====
    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)  # Mirror تصویر

        results = pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if not results.pose_landmarks:
            self.last_lm = None
            return

        lm = results.pose_landmarks.landmark
        self.last_lm = lm

        h, w = frame.shape[:2]
        right, left = self.calculate_lateral_flexion(
            lm[mp_pose.PoseLandmark.NOSE],
            lm[mp_pose.PoseLandmark.LEFT_SHOULDER],
            lm[mp_pose.PoseLandmark.RIGHT_SHOULDER],
            w, h
        )

        self.lateral_right = smooth(self.right_buf, right)
        self.lateral_left  = smooth(self.left_buf, left)

        # Update ProgressBars safely
        if self.lateral_right is not None:
            self.ids.right_bar.value = self.lateral_right
            self.ids.right_label.text = f"➡️ Right Flexion: {safe_int(self.lateral_right)}°"
        if self.lateral_left is not None:
            self.ids.left_bar.value = self.lateral_left
            self.ids.left_label.text  = f"⬅️ Left Flexion: {safe_int(self.lateral_left)}°"

        # Draw line from neck center to nose
        neck_x_px = int(((lm[mp_pose.PoseLandmark.LEFT_SHOULDER].x +
                          lm[mp_pose.PoseLandmark.RIGHT_SHOULDER].x)/2)*w)
        neck_y_px = int(((lm[mp_pose.PoseLandmark.LEFT_SHOULDER].y +
                          lm[mp_pose.PoseLandmark.RIGHT_SHOULDER].y)/2)*h)

        if self.lateral_right is not None and self.lateral_left is not None:
            max_angle = max(self.lateral_right, self.lateral_left)
            color = (0,255,0) if self.min_angle <= max_angle <= self.max_angle else (0,0,255)
        else:
            color = (0,0,255)

        cv2.line(frame,
                 (neck_x_px, neck_y_px),
                 (int(lm[mp_pose.PoseLandmark.NOSE].x*w), int(lm[mp_pose.PoseLandmark.NOSE].y*h)),
                 color, 4)

        buf = cv2.flip(frame,0).tobytes()
        if not self.texture:
            self.texture = Texture.create(size=(w,h), colorfmt='bgr')
        self.texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = self.texture
        self.current_frame = frame.copy()

        self.ids.snapshot_angle_big.text = f"Right Flexion: {safe_int(self.lateral_right)}° | Left Flexion: {safe_int(self.lateral_left)}°"

    # ===== Capture =====
    def capture_image(self):
        if self.current_frame is None:
            return

        import time

        filename = f"neck_capture_{int(time.time())}.png"
        cv2.imwrite(filename, self.current_frame)

        buf = cv2.flip(self.current_frame, 0).tobytes()
        tex = Texture.create(size=(self.current_frame.shape[1], self.current_frame.shape[0]), colorfmt='bgr')
        tex.blit_buffer(buf,colorfmt='bgr',bufferfmt='ubyte')
        self.ids.snapshot_img.texture = tex

        self.ids.snapshot_angle_label.text = f"R: {safe_int(self.lateral_right)} / L: {safe_int(self.lateral_left)}°"
        self.ids.snapshot_angle_big.text = f"R: {safe_int(self.lateral_right)}° / L: {safe_int(self.lateral_left)}°"

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        session_id = getattr(self, "current_session_id", None)

        cursor.execute("""
            INSERT INTO JointAngles (session_id, joint_name, left_angle, right_angle, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (session_id, "NeckLateralFlexion", self.lateral_left, self.lateral_right, timestamp))

        conn.commit()
        conn.close()
        print(f"Captured and saved to DB with session_id={session_id}")

    # ===== Save ROM =====
    def save_rom(self):
        if not self.current_session_id:
            print("❌ Cannot save ROM: session not started")
            return
        min_angle = self.min_angle
        max_angle = self.max_angle
        rom = max_angle - min_angle
        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ROMs (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
        """, (self.current_session_id, self.current_patient_id, "🧠 Neck Lateral Flexion", min_angle, max_angle, rom))
        conn.commit()
        conn.close()
        print(f"✅ Neck ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    # ===== Back =====
    def go_back(self):
        self.manager.current = "main"


#------------------ left hip-------------------
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import sqlite3
import math
import arabic_reshaper
from bidi.algorithm import get_display
from mediapipe import solutions as mp_solutions

mp_pose = mp_solutions.pose
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# ---------- Utils ----------
def fix_farsi(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

def vector(p1, p2):
    return [p2.x - p1.x, p2.y - p1.y]

def angle_between(v1, v2):
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1 * mag2 == 0:
        return None
    cos = max(min(dot / (mag1 * mag2), 1), -1)
    return math.degrees(math.acos(cos))

def calculate_hip_angle(hip, knee, shoulder):
    """Same logic as RightHip: angle at HIP between trunk(hip->shoulder) and leg(hip->knee)."""
    if not hip or not knee or not shoulder:
        return None
    trunk = vector(hip, shoulder)
    leg = vector(hip, knee)
    return angle_between(trunk, leg)

def draw_custom_connections(frame, lm, connections, color=(0, 1, 0)):
    h, w = frame.shape[:2]
    for start, end in connections:
        p1 = lm[start]
        p2 = lm[end]
        cv2.line(
            frame,
            (int(p1.x * w), int(p1.y * h)),
            (int(p2.x * w), int(p2.y * h)),
            tuple([int(c * 255) for c in color]),
            4
        )

def get_db_path(name):
    return name

# ---------- Screen ----------
class LeftHipScreen(Screen):
    left_abd = None
    left_add = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    min_angle = NumericProperty(0)
    max_angle = NumericProperty(180)

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("🎥 Record Angles")
        self.ids.txt_hip.text = fix_farsi("🦵 Evaluation of the Left Hip joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1 / 30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def get_smooth_angle(self, angle_queue, new_angle, max_len=10):
        # مثل RightHip: از _angle_queue داخلی استفاده می‌کنه
        if not hasattr(self, "_angle_queue"):
            self._angle_queue = []
        if new_angle is None:
            return None
        self._angle_queue.append(new_angle)
        if len(self._angle_queue) > max_len:
            self._angle_queue.pop(0)
        return sum(self._angle_queue) / len(self._angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.left_abd = None
        self.left_add = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            # ✅ Same as RightHip, but LEFT landmarks
            angle = calculate_hip_angle(
                lm[mp_pose.PoseLandmark.LEFT_HIP],
                lm[mp_pose.PoseLandmark.LEFT_KNEE],
                lm[mp_pose.PoseLandmark.LEFT_SHOULDER],
            )
            angle = self.get_smooth_angle([], angle)

            if angle is not None:
                self.left_abd = int(angle)
                self.left_add = int(180 - angle)

            # ✅ Range check based on Adduction (left_add) مثل RightHip جدید
            line_color = (0, 1, 0) if (self.left_add is None) or (self.min_angle <= self.left_add <= self.max_angle) else (1, 0, 0)

            left_connections = [
                (mp_pose.PoseLandmark.LEFT_HIP, mp_pose.PoseLandmark.LEFT_KNEE),
                (mp_pose.PoseLandmark.LEFT_KNEE, mp_pose.PoseLandmark.LEFT_ANKLE),
            ]
            draw_custom_connections(frame, lm, left_connections, color=line_color)

        self.update_ui()
        self.update_camera(frame)

    def update_ui(self):
        abd = self.left_abd if self.left_abd is not None else "-"
        add = self.left_add if self.left_add is not None else "-"

        self.ids.left_abd_label.text = fix_farsi(f"↗️ Abduction: {abd}°")
        self.ids.left_add_label.text = fix_farsi(f"↘️ Adduction: {add}°")

        self.ids.left_abd_bar.value = abd if isinstance(abd, int) else 0
        self.ids.left_add_bar.value = add if isinstance(add, int) else 0

        if isinstance(abd, int) and isinstance(add, int):
            self.ids.snapshot_angle_label.text = fix_farsi(f"📐 Abduction: {abd}° | Adduction: {add}°")
        else:
            self.ids.snapshot_angle_label.text = "-"

        # ✅ Status/Color based on Adduction
        if isinstance(add, int):
            in_range = self.min_angle <= add <= self.max_angle
            self.ids.snapshot_status_label.color = (0, 1, 0, 1) if in_range else (1, 0, 0, 1)
            self.ids.snapshot_status_label.text = fix_farsi("✅ In range (Adduction)") if in_range else fix_farsi("⛔ Out of range (Adduction)")
        else:
            self.ids.snapshot_status_label.color = (1, 1, 0.2, 1)
            self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def update_camera(self, frame):
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt="bgr")
        texture.blit_buffer(buf, colorfmt="bgr", bufferfmt="ubyte")
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt="bgr")
        texture.blit_buffer(buf, colorfmt="bgr", bufferfmt="ubyte")
        self.ids.snapshot_img.texture = texture

        abd = self.left_abd if self.left_abd is not None else "-"
        add = self.left_add if self.left_add is not None else "-"

        self.ids.snapshot_angle_label.text = fix_farsi(f"↗️ Abduction: {abd}° | ↘️ Adduction: {add}°")
        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.left_abd is None or self.left_add is None:
            return

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()

        # ستون left_angle مطابق ساختار قبلی شما
        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, left_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftHip_Abduction", self.left_abd),
        )

        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, left_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "LeftHip_Adduction", self.left_add),
        )

        conn.commit()
        conn.close()

    # ===== Save ROM =====
    def save_rom(self):
        if self.current_session_id is None:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_angle
        max_angle = self.max_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs
            (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                self.current_session_id,
                self.current_patient_id,
                "Left Hip",
                min_angle,
                max_angle,
                rom
            )
        )
        conn.commit()
        conn.close()
        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def set_min_angle(self, val):
        self.min_angle = val

    def set_max_angle(self, val):
        self.max_angle = val

    def go_back(self):
        self.manager.current = "main"

#----------------right hip----------------
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import sqlite3
import math
import arabic_reshaper
from bidi.algorithm import get_display
from mediapipe import solutions as mp_solutions

mp_pose = mp_solutions.pose
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# ---------- Utils ----------
def fix_farsi(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

def vector(p1, p2):
    return [p2.x - p1.x, p2.y - p1.y]

def angle_between(v1, v2):
    dot = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1 * mag2 == 0:
        return None
    cos = max(min(dot / (mag1 * mag2), 1), -1)
    return math.degrees(math.acos(cos))

def calculate_hip_angle(hip, knee, shoulder):
    if not hip or not knee or not shoulder:
        return None
    trunk = vector(hip, shoulder)
    leg = vector(hip, knee)
    return angle_between(trunk, leg)

def draw_custom_connections(frame, lm, connections, color=(0, 1, 0)):
    h, w = frame.shape[:2]
    for start, end in connections:
        p1 = lm[start]
        p2 = lm[end]
        cv2.line(
            frame,
            (int(p1.x * w), int(p1.y * h)),
            (int(p2.x * w), int(p2.y * h)),
            tuple([int(c * 255) for c in color]),
            4
        )

def get_db_path(name):
    return name

# ---------- Screen ----------
class RightHipScreen(Screen):
    right_abd = None
    right_add = None
    current_frame = None
    current_session_id = None
    current_patient_id = None

    min_angle = NumericProperty(0)
    max_angle = NumericProperty(180)

    def on_kv_post(self, base_widget):
        self.ids.btn_capture.text = fix_farsi("🎥 Record Angles")
        self.ids.txt_hip.text = fix_farsi("🦵 Evaluation of the Right Hip joint")
        self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def on_enter(self):
        Clock.schedule_interval(self.update, 1/30)

    def on_leave(self):
        Clock.unschedule(self.update)

    def get_smooth_angle(self, angle_queue, new_angle, max_len=10):
        if not hasattr(self, "_angle_queue"):
            self._angle_queue = []
        if new_angle is None:
            return None
        self._angle_queue.append(new_angle)
        if len(self._angle_queue) > max_len:
            self._angle_queue.pop(0)
        return sum(self._angle_queue) / len(self._angle_queue)

    def update(self, dt):
        ret, frame = cap.read()
        if not ret:
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        self.right_abd = None
        self.right_add = None

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            angle = calculate_hip_angle(
                lm[mp_pose.PoseLandmark.RIGHT_HIP],
                lm[mp_pose.PoseLandmark.RIGHT_KNEE],
                lm[mp_pose.PoseLandmark.RIGHT_SHOULDER]
            )
            angle = self.get_smooth_angle([], angle)

            if angle is not None:
                self.right_abd = int(angle)
                self.right_add = int(180 - angle)

            # ✅ محدوده بر اساس Adduction (right_add)
            line_color = (0, 1, 0) if (self.right_add is None) or (self.min_angle <= self.right_add <= self.max_angle) else (1, 0, 0)

            right_connections = [
                (mp_pose.PoseLandmark.RIGHT_HIP, mp_pose.PoseLandmark.RIGHT_KNEE),
                (mp_pose.PoseLandmark.RIGHT_KNEE, mp_pose.PoseLandmark.RIGHT_ANKLE)
            ]
            draw_custom_connections(frame, lm, right_connections, color=line_color)

        self.update_ui()
        self.update_camera(frame)

    def update_ui(self):
        abd = self.right_abd if self.right_abd is not None else "-"
        add = self.right_add if self.right_add is not None else "-"

        self.ids.right_abd_label.text = fix_farsi(f"↗️ Abduction: {abd}°")
        self.ids.right_add_label.text = fix_farsi(f"↘️ Adduction: {add}°")

        self.ids.right_abd_bar.value = abd if isinstance(abd, int) else 0
        self.ids.right_add_bar.value = add if isinstance(add, int) else 0

        if isinstance(abd, int) and isinstance(add, int):
            self.ids.snapshot_angle_label.text = fix_farsi(f"📐 Abduction: {abd}° | Adduction: {add}°")
        else:
            self.ids.snapshot_angle_label.text = "-"

        # ✅ Status/Color بر اساس Adduction
        if isinstance(add, int):
            in_range = self.min_angle <= add <= self.max_angle
            self.ids.snapshot_status_label.color = (0, 1, 0, 1) if in_range else (1, 0, 0, 1)
            self.ids.snapshot_status_label.text = fix_farsi("✅ In range (Adduction)") if in_range else fix_farsi("⛔ Out of range (Adduction)")
        else:
            self.ids.snapshot_status_label.color = (1, 1, 0.2, 1)
            self.ids.snapshot_status_label.text = fix_farsi("📊 Status")

    def update_camera(self, frame):
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.cam_feed.texture = texture
        self.current_frame = frame.copy()

    def capture_image(self):
        if self.current_frame is None:
            return

        frame = self.current_frame
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.ids.snapshot_img.texture = texture

        abd = self.right_abd if self.right_abd is not None else "-"
        add = self.right_add if self.right_add is not None else "-"

        self.ids.snapshot_angle_label.text = fix_farsi(f"↗️ Abduction: {abd}° | ↘️ Adduction: {add}°")
        self.save_joint_angle()

    def save_joint_angle(self):
        if self.current_session_id is None or self.right_abd is None or self.right_add is None:
            return

        db_path = get_db_path("phy.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightHip_Abduction", self.right_abd)
        )

        cursor.execute(
            """
            INSERT INTO JointAngles (session_id, joint_name, right_angle, timestamp)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (self.current_session_id, "RightHip_Adduction", self.right_add)
        )

        conn.commit()
        conn.close()

    # ===== Save ROM =====
    def save_rom(self):
        if self.current_session_id is None:
            print("❌ Cannot save ROM: session not started")
            return

        min_angle = self.min_angle
        max_angle = self.max_angle
        rom = max_angle - min_angle

        conn = sqlite3.connect(get_db_path("phy.db"))
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO ROMs
            (session_id, patient_id, joint_name, min_angle, max_angle, rom, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                self.current_session_id,
                self.current_patient_id,
                "Right Hip",
                min_angle,
                max_angle,
                rom
            )
        )
        conn.commit()
        conn.close()
        print(f"✅ ROM saved: min={min_angle}, max={max_angle}, ROM={rom}")

    def set_min_angle(self, val):
        self.min_angle = val

    def set_max_angle(self, val):
        self.max_angle = val

    def go_back(self):
        self.manager.current = "main"

# --------------- App --------------------
from kivy.core.window import Window
from kivy.clock import Clock

class MyApp(MDApp):
    def resource_path(self, filename):
        if hasattr(sys, "_MEIPASS"):
            return os.path.join(sys._MEIPASS, filename)
        return os.path.join(os.path.abspath("."), filename)

    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(PatientsScreen(name="patients"))
        sm.add_widget(PatientHistoryScreen(name="patient_history"))
        sm.add_widget(PatientHistoryDetailScreen(name="history"))
        sm.add_widget(SessionScreen(name="session"))
        sm.add_widget(MainScreen(name="main"))
        sm.add_widget(ElbowScreen(name="Left elbow"))
        sm.add_widget(RightElbowScreen(name="Right elbow"))
        sm.add_widget(LeftWristScreen(name="left wrist"))
        sm.add_widget(RightWristScreen(name="Right wrist"))
        sm.add_widget(RightKneeScreen(name="Right knee"))
        sm.add_widget(LeftKneeScreen(name="Left knee"))
        sm.add_widget(LeftAnkleScreen(name="left ankle"))
        sm.add_widget(ShoulderAbAdRightScreen(name="right shoulder"))
        sm.add_widget(ShoulderAbAdScreen(name="left shoulder"))
        sm.add_widget(FingersScreen(name="fingers"))
        sm.add_widget(NeckLateralFlexionScreen(name="Neck"))
        sm.add_widget(LeftHipScreen(name="Left Hip"))
        sm.add_widget(RightHipScreen(name="Right Hip"))

        # ✅ ماکسیمایز بعد از ساخته شدن پنجره (کادر بالا می‌مونه)
        Clock.schedule_once(lambda dt: Window.maximize(), 0)

        return sm

    def on_stop(self):
        cap.release()


if __name__ == "__main__": MyApp().run()



