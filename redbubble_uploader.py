# -*- coding: utf-8 -*-
"""
Redbubble Auto Uploader — رفع تلقائي للتصاميم إلى Redbubble
"""

import os, time, pickle
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

COOKIES_FILE = os.path.join(os.path.dirname(__file__), "rb_cookies.pkl")

REDBUBBLE_HOME = "https://www.redbubble.com"
REDBUBBLE_LOGIN = "https://www.redbubble.com/auth/sign_in"
REDBUBBLE_UPLOAD = "https://www.redbubble.com/portfolio/images/new"

class RedbubbleUploader:

    def __init__(self, username="", password="", headless=False, status_callback=None):
        self.username = username
        self.password = password
        self.headless = headless
        self.status = status_callback or print
        self.driver = None
        self.wait = None
        self._started = False

    def log(self, msg):
        try:
            self.status(msg)
        except UnicodeEncodeError:
            plain = msg.encode("ascii", errors="replace").decode("ascii")
            self.status(plain)
        except:
            pass

    def _init_driver(self):
        from selenium.webdriver.chrome.service import Service as ChromeService
        options = webdriver.ChromeOptions()
        options.add_argument("--window-size=1280,900")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        user_data = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chrome_profile")
        options.add_argument(f"--user-data-dir={user_data}")

        if self.headless:
            options.add_argument("--headless=new")

        self.log("Installing ChromeDriver...")
        driver_path = ChromeDriverManager().install()
        self.log(f"ChromeDriver: {driver_path}")
        service = ChromeService(driver_path)
        self.driver = webdriver.Chrome(service=service, options=options)
        self.log("Browser opened successfully")
        self.wait = WebDriverWait(self.driver, 30)

    def _save_cookies(self):
        try:
            data = {
                "cookies": self.driver.get_cookies(),
                "saved_at": time.time(),
                "username": self.username
            }
            with open(COOKIES_FILE, "wb") as f:
                pickle.dump(data, f)
            self.log("✅ تم حفظ الكوكيز")
            return True
        except Exception as e:
            self.log(f"⚠️ فشل حفظ الكوكيز: {e}")
            return False

    def _load_cookies(self):
        if not os.path.exists(COOKIES_FILE):
            return None
        try:
            with open(COOKIES_FILE, "rb") as f:
                data = pickle.load(f)
            if data.get("username") and data["username"] != self.username:
                return None
            return data["cookies"]
        except:
            return None

    def _inject_cookies(self, cookies):
        try:
            self.driver.get(REDBUBBLE_HOME)
            time.sleep(2)
            for c in cookies:
                try:
                    self.driver.add_cookie(c)
                except:
                    pass
            self.driver.get(REDBUBBLE_HOME + "/portfolio/images")
            time.sleep(4)
            if "sign_in" not in self.driver.current_url:
                return True
        except:
            pass
        return False

    def _wait_for_manual_login(self, timeout=300):
        self.log("🔓 يرجى تسجيل الدخول يدوياً في المتصفح...")
        self.driver.get(REDBUBBLE_LOGIN)
        self.log("⏳ انتظر حتى تسجل دخولك (الوقت المتبقي: 5 دقائق)...")

        for i in range(timeout):
            time.sleep(1)
            try:
                if "sign_in" not in self.driver.current_url and "auth" not in self.driver.current_url:
                    self.log(f"✅ تم اكتشاف تسجيل الدخول بعد {i+1} ثانية")
                    time.sleep(3)
                    self._save_cookies()
                    return True
            except:
                pass
            if i % 60 == 0 and i > 0:
                self.log(f"⏳ لا زلت أنتظر... ({i//60} دقيقة)")

        self.log("❌ انتهى وقت الانتظار (5 دقائق)")
        return False

    def login(self):
        try:
            self.log("🚀 فتح المتصفح...")
            self._init_driver()
            self._started = True

            cookies = self._load_cookies()
            if cookies:
                self.log("🔑 محاولة استعادة الجلسة السابقة...")
                if self._inject_cookies(cookies):
                    self.log("✅ تم تسجيل الدخول من الكوكيز")
                    return True
                self.log("ℹ️ الكوكيز منتهية - يلزم تسجيل دخول جديد")

            if self.username and self.password:
                self.log(f"👤 محاولة تسجيل الدخول التلقائي...")
                self.driver.get(REDBUBBLE_LOGIN)
                time.sleep(4)

                try:
                    login_field = self.wait.until(
                        EC.presence_of_element_located((By.NAME, "user[login]"))
                    )
                    login_field.send_keys(self.username)

                    pass_field = self.driver.find_element(By.NAME, "user[password]")
                    pass_field.send_keys(self.password)

                    self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
                    time.sleep(6)

                    if "sign_in" not in self.driver.current_url:
                        self._save_cookies()
                        self.log("✅ تم تسجيل الدخول تلقائياً")
                        return True
                    else:
                        self.log("⚠️ الدخول التلقائي لم يكتمل (CAPTCHA)")
                except Exception as e:
                    self.log(f"⚠️ فشل الملء التلقائي: {e}")

            return self._wait_for_manual_login()

        except Exception as e:
            self.log(f"❌ خطأ: {e}")
            return False

    def upload(self, image_path, title="My Sticker", tags=None):
        if tags is None:
            tags = ["cute sticker", "kawaii sticker"]
        if not self._started or self.driver is None:
            self.log("⚠️ لم يتم تسجيل الدخول بعد")
            return False

        try:
            self.driver.get(REDBUBBLE_UPLOAD)
            self.log("📄 فتح صفحة الرفع...")
            time.sleep(5)

            file_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
            file_input.send_keys(os.path.abspath(image_path))
            self.log(f"📤 تم رفع: {os.path.basename(image_path)}")
            time.sleep(6)

            for attempt in range(5):
                try:
                    title_input = self.wait.until(
                        EC.presence_of_element_located((By.NAME, "title")),
                        timeout=8
                    )
                    title_input.clear()
                    title_input.send_keys(title[:255])
                    self.log(f"🏷️ العنوان: {title[:30]}...")
                    break
                except TimeoutException:
                    time.sleep(3)
            else:
                self.log("⚠️ لم أجد حقل العنوان")

            try:
                tags_str = ", ".join(tags[:50])
                tag_input = self.driver.find_element(By.NAME, "tags")
                tag_input.clear()
                tag_input.send_keys(tags_str)
                self.log(f"🏷️ تم إدخال {len(tags)} Tag")
            except:
                self.log("⚠️ لم أجد حقل Tags")

            time.sleep(2)

            try:
                btns = self.driver.find_elements(By.CSS_SELECTOR, "button[type='submit'], button")
                for btn in btns:
                    txt = btn.text.lower()
                    if "publish" in txt or "save" in txt or "submit" in txt:
                        btn.click()
                        self.log("✅ تم النشر!")
                        time.sleep(4)
                        return True
            except:
                pass

            self.log("⚠️ لزم تنشر يدوياً - المتصفح مفتوح")
            return True

        except Exception as e:
            self.log(f"❌ خطأ في الرفع: {e}")
            return False

    def close(self):
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
            self._started = False
