#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Redbubble AI Designer — GUI自動設計ツール
AIを活用したRedbubbleステッカー自動生成 + 書き出し
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import json, os, threading, time, io, random, sys
from PIL import Image, ImageTk, ImageDraw
import requests
import hashlib

from redbubble_uploader import RedbubbleUploader

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─── 設定 ─────────────────────────────────────────────
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

DEFAULT_CONFIG = {
    "leonardo_api_key": "",
    "openai_api_key": "",
    "output_dir": os.path.join(os.path.dirname(__file__), "output"),
    "image_size": 2400,
    "rb_username": "",
    "rb_password": "",
}

FALLBACK_PROMPTS = [
    "cute kawaii cat drinking boba tea, minimal flat illustration, sticker design, white background, pastel colors, bold outline, high quality",
    "adorable kawaii frog sitting on mushroom, simple flat design, sticker style, white background, green pastel colors, cute expression",
    "tiny kawaii bear with honey pot, minimal illustration, sticker design, soft yellow brown colors, flat art style, bold outline",
    "funny cat with sunglasses, minimal sticker design, bold outline, white background, flat illustration, trendy style",
    "grumpy kawaii avocado with face, cute sticker design, flat minimal art, green colors, white background, simple bold outline",
    "sleepy sloth hanging on branch, kawaii style, minimal sticker, pastel purple, flat illustration, cute eyes",
    "cute mushroom with smiley face, cottagecore aesthetic, minimal sticker design, flat illustration, soft red white, bold outline",
    "tiny kawaii sun with sleepy face, minimal flat sticker, yellow pastel colors, bold outline",
    "aesthetic moon and stars, minimal kawaii style, sticker design, dark blue gold colors",
    "cute little planet earth with face, kawaii style, minimal sticker, flat illustration, blue green",
    "kawaii panda eating bamboo, minimal flat design, sticker, white background, black white pastel",
    "cute little ghost with blush, kawaii halloween sticker, minimal flat, white bg, soft purple",
    "adorable kawaii raccoon with mask, minimal sticker, flat design, gray pastel, bold outline",
    "cute strawberry with face, kawaii food sticker, minimal red pink, white background, bold outline",
    "kawaii little cloud with rainbow, minimal aesthetic sticker, pastel blue, flat illustration",
    "cute penguin in scarf, kawaii winter sticker, minimal flat, white bg, soft blue, bold outline",
    "kawaii donut with sprinkles, cute food sticker, minimal pink, flat design, white background",
    "cute little cactus in pot, kawaii desert sticker, minimal green, flat illustration, bold outline",
    "kawaii bunny with flower crown, aesthetic sticker, minimal pastel, white bg, cute expression",
    "cute narwhal swimming, kawaii ocean sticker, minimal blue purple, flat design, white background",
]

BASE_TAGS = [
    "cute sticker", "kawaii sticker", "aesthetic sticker", "laptop sticker",
    "water bottle sticker", "sticker pack", "cute art", "kawaii art",
    "flat design", "minimal sticker", "trendy sticker", "aesthetic art",
    "cute illustration", "kawaii illustration", "minimal art"
]

CATEGORY_TAGS = {
    "حيوانات": ["cat sticker", "cute cat", "cat lover", "kitten", "cute animal", "animal lover", "pet sticker"],
    "طعام": ["food sticker", "cute food", "kawaii food", "foodie", "boba sticker", "coffee sticker"],
    "فضاء": ["space sticker", "planet sticker", "galaxy art", "cosmic", "astronaut", "star sticker"],
    "طبيعة": ["nature sticker", "cottagecore", "mushroom sticker", "forest", "flower sticker", "garden"],
    "مضحك": ["funny sticker", "meme sticker", "funny art", "cute meme", "sarcastic sticker"],
    "فانتازيا": ["fantasy sticker", "magic sticker", "fairy", "dreamy art", "mystical", "witchy"],
}

# ─── Utility ────────────────────────────────────────────

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return dict(DEFAULT_CONFIG)

def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def get_output_dir(cfg):
    d = cfg["output_dir"]
    os.makedirs(d, exist_ok=True)
    return d

# ─── Image Generators ────────────────────────────────────
# Multiple backends: Free (no API key), Leonardo AI, HuggingFace

LEONARDO_API = "https://cloud.leonardo.ai/api/rest/v1"

GEN_BACKENDS = ["مجاني (توليد محلي)", "Leonardo AI"]

def leonardo_generate(api_key, prompt, size=2400, timeout=90):
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "prompt": prompt,
        "modelId": "b6c3cd4b-0e35-4f6b-8bbd-8d7e0e2f3a1b",
        "width": size, "height": size,
        "num_images": 1,
        "presetStyle": "DYNAMIC",
        "contrast": 8,
        "alchemy": True,
        "photoReal": False,
    }
    r = requests.post(f"{LEONARDO_API}/generations", json=payload, headers=headers, timeout=15)
    r.raise_for_status()
    gen_id = r.json()["sdGenerationJob"]["generationId"]
    for _ in range(timeout):
        r2 = requests.get(f"{LEONARDO_API}/generations/{gen_id}", headers=headers, timeout=10)
        data = r2.json()
        if data["generations_by_pk"].get("status") == "COMPLETE":
            img_url = data["generations_by_pk"]["generated_images"][0]["url"]
            img_data = requests.get(img_url, timeout=30).content
            return Image.open(io.BytesIO(img_data))
        time.sleep(2)
    raise TimeoutError("Image generation timed out")

def make_kawaii_sticker(prompt="", size=1024):
    import math, random
    img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2
    r = size // 3

    colors = ["#FF6B8A", "#FFB3C6", "#C8E6C9", "#81D4FA", "#CE93D8", "#FFD54F", "#A5D6A7", "#F48FB1"]
    main_color = random.choice(colors)
    shape_type = random.choice(["circle", "heart", "cloud", "square_round", "star"])

    if shape_type == "circle":
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=main_color, outline="#333333", width=12)
    elif shape_type == "heart":
        pts = []
        for a in range(0, 360):
            rad = math.radians(a)
            px = cx + int(r * 0.8 * (math.sin(rad) ** 3))
            py = cy - int(r * 0.65 * (math.cos(rad) - 0.5 * math.cos(2*rad) - 0.2 * math.cos(3*rad)))
            pts.append((px, py))
        draw.polygon(pts, fill=main_color, outline="#333333", width=8)
    elif shape_type == "star":
        pts = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            rad_r = r if i % 2 == 0 else r // 2
            pts.append((cx + int(rad_r * math.cos(angle)), cy + int(rad_r * math.sin(angle))))
        draw.polygon(pts, fill=main_color, outline="#333333", width=8)
    elif shape_type == "cloud":
        for ox, oy, sr in [(0, -r//4, r//2), (r//3, -r//6, r//3), (-r//3, -r//6, r//3), (0, r//6, r//3)]:
            draw.ellipse([cx+ox-sr, cy+oy-sr, cx+ox+sr, cy+oy+sr], fill=main_color, outline="#333333", width=8)
    else:
        rs = r
        draw.rounded_rectangle([cx-rs, cy-rs, cx+rs, cy+rs], radius=r//4, fill=main_color, outline="#333333", width=12)

    eye_r = max(size // 40, 4)
    eye_y = cy - r // 4
    eye_spacing = r // 3
    draw.ellipse([cx-eye_spacing-eye_r, eye_y-eye_r, cx-eye_spacing+eye_r, eye_y+eye_r], fill="#333333")
    draw.ellipse([cx+eye_spacing-eye_r, eye_y-eye_r, cx+eye_spacing+eye_r, eye_y+eye_r], fill="#333333")

    blush_r = r // 6
    draw.ellipse([cx-eye_spacing-blush_r, cy-blush_r, cx-eye_spacing+blush_r, cy], fill="#FFB3C6")
    draw.ellipse([cx+eye_spacing-blush_r, cy-blush_r, cx+eye_spacing+blush_r, cy], fill="#FFB3C6")

    mouth_y = cy + r // 4
    draw.arc([cx-r//4, mouth_y-r//8, cx+r//4, mouth_y+r//8], 0, 180, fill="#333333", width=max(size//80, 3))
    return img

def generate_image(backend, prompt, size=2400, api_key=""):
    if backend == "Leonardo AI":
        if not api_key:
            raise ValueError("Leonardo API key required")
        return leonardo_generate(api_key, prompt, size)
    elif "مجاني" in backend:
        return make_kawaii_sticker(prompt, min(size, 1024))
    else:
        raise ValueError(f"Unknown backend: {backend}")

# ─── AI Prompt Generator (OpenAI) ───────────────────────

def ai_generate_prompt(api_key, category, style="kawaii minimal"):
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "أنت مصمم ستيكرات Redbubble. اكتب برومبت إنجليزي واحد فقط بدون شرح لتصميم ستيكر كيوت. استخدم: sticker design, minimal flat, white background, transparent background, bold outline, high quality"},
            {"role": "user", "content": f"صمم ستيكر {category} بأسلوب {style}"}
        ],
        max_tokens=80, temperature=0.8
    )
    return resp.choices[0].message.content.strip()

# ─── Rembg background removal ──────────────────────────

def remove_background(image, model_name="u2net"):
    from rembg import remove as rembg_remove, new_session
    session = new_session(model_name)
    img_bytes = io.BytesIO()
    image.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    result = rembg_remove(img_bytes.read(), session=session)
    return Image.open(io.BytesIO(result))

# ─── Tag generator ──────────────────────────────────────

def generate_tags(category, keywords=""):
    tags = list(BASE_TAGS)
    if category in CATEGORY_TAGS:
        tags.extend(CATEGORY_TAGS[category])
    if keywords:
        kw = [k.strip() for k in keywords.split(",") if k.strip()]
        tags.extend(kw)
    seen = set()
    unique = []
    for t in tags:
        low = t.lower().strip()
        if low not in seen:
            seen.add(low)
            unique.append(t.lower().strip())
    return unique[:50]

# ─── Resize to fit ──────────────────────────────────────

def resize_to_fit(img, max_w, max_h):
    w, h = img.size
    ratio = min(max_w / w, max_h / h)
    return img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

# ═══════════════════════════════════════════════════════
#  GUI Application
# ═══════════════════════════════════════════════════════

class RedbubbleApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.cfg = load_config()
        self.generated_image = None
        self.processed_image = None

        self.title("Redbubble AI Designer — مصمم الستيكرات الذكي")
        self.geometry("1200x800")
        self.minsize(1000, 700)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tab = ctk.CTkTabview(self, anchor="nw")
        self.tab.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.tab.add("🤖 توليد البرومبت")
        self.tab.add("🎨 توليد الصور")
        self.tab.add("✂️ إزالة الخلفية")
        self.tab.add("🏷️ توليد Tags")
        self.tab.add("📤 رفع لـ Redbubble")
        self.tab.add("⚙️ الإعدادات")

        self.build_prompt_tab()
        self.build_image_tab()
        self.build_bg_tab()
        self.build_tags_tab()
        self.build_upload_tab()
        self.build_settings_tab()

        # Status bar
        self.status = ctk.CTkLabel(self, text="[OK] Jarez", anchor="w", fg_color=("gray85", "gray20"))
        self.status.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))

    def set_status(self, msg):
        try:
            self.status.configure(text=msg)
        except UnicodeEncodeError:
            self.status.configure(text=msg.encode("ascii", errors="replace").decode("ascii"))
        self.update_idletasks()

    # ─── Tab 1: Prompt Generator ──────────────────────────

    def build_prompt_tab(self):
        f = self.tab.tab("🤖 توليد البرومبت")
        f.grid_columnconfigure(1, weight=1)
        f.grid_rowconfigure(4, weight=1)

        ctk.CTkLabel(f, text="فئة التصميم:", font=("Arial", 14)).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.prompt_category = ctk.CTkComboBox(f, values=list(CATEGORY_TAGS.keys()) + ["عشوائي"], width=200)
        self.prompt_category.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.prompt_category.set("حيوانات")

        ctk.CTkLabel(f, text="الأسلوب:", font=("Arial", 14)).grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.prompt_style = ctk.CTkComboBox(f, values=["kawaii minimal", "aesthetic", "cottagecore", "funny cartoon", "flat design"], width=200)
        self.prompt_style.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        self.prompt_style.set("kawaii minimal")

        btn_frame = ctk.CTkFrame(f, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=2, pady=5)

        ctk.CTkButton(btn_frame, text="🧠 توليد بالذكاء الاصطناعي", command=self.ai_generate_prompt_thread, width=200).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🎲 عشوائي (بدون API)", command=self.random_prompt, width=200).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="📋 نسخ البرومبت", command=self.copy_prompt, width=150).pack(side="left", padx=5)

        ctk.CTkLabel(f, text="البرومبت الناتج:", font=("Arial", 14)).grid(row=3, column=0, padx=10, pady=(15, 5), sticky="w")
        self.prompt_text = ctk.CTkTextbox(f, height=200, wrap="word")
        self.prompt_text.grid(row=4, column=0, columnspan=2, padx=10, pady=5, sticky="nsew")
        self.prompt_text.insert("1.0", "اضغط على 'عشوائي' أو 'توليد بالذكاء الاصطناعي' لبدء...")

    def random_prompt(self):
        cat = self.prompt_category.get()
        if cat == "عشوائي":
            candidates = FALLBACK_PROMPTS
        else:
            idx = list(CATEGORY_TAGS.keys()).index(cat) if cat in CATEGORY_TAGS else random.randint(0, len(CATEGORY_TAGS)-1)
            candidates = [p for p in FALLBACK_PROMPTS]
        prompt = random.choice(candidates)
        self.prompt_text.delete("1.0", "end")
        self.prompt_text.insert("1.0", prompt)
        self.set_status("✅ تم توليد برومبت عشوائي")

    def ai_generate_prompt_thread(self):
        threading.Thread(target=self._ai_generate_prompt, daemon=True).start()

    def _ai_generate_prompt(self):
        api_key = self.cfg.get("openai_api_key", "")
        if not api_key:
            self.set_status("⚠️ مطلوب مفتاح OpenAI API - استخدم الزر العشوائي بدلاً منه")
            messagebox.showinfo("مفتاح API", "مفتاح OpenAI غير موجود.\nاستخدم زر 'عشوائي' لتوليد برومبت بدون API.")
            return
        cat = self.prompt_category.get()
        if cat == "عشوائي":
            cat = random.choice(list(CATEGORY_TAGS.keys()))
        style = self.prompt_style.get()
        self.set_status(f"جاري توليد برومبت {cat}...")
        try:
            prompt = ai_generate_prompt(api_key, cat, style)
            self.prompt_text.delete("1.0", "end")
            self.prompt_text.insert("1.0", prompt)
            self.set_status("تم توليد البرومبت بالذكاء الاصطناعي")
        except Exception as e:
            self.set_status(f"فشل: {e}")

    def copy_prompt(self):
        txt = self.prompt_text.get("1.0", "end-1c").strip()
        if txt:
            self.clipboard_clear()
            self.clipboard_append(txt)
            self.set_status("📋 تم نسخ البرومبت")

    # ─── Tab 2: Image Generator ──────────────────────────

    def build_image_tab(self):
        f = self.tab.tab("🎨 توليد الصور")
        f.grid_columnconfigure(1, weight=1)
        f.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(f, text="البرومبت:", font=("Arial", 14)).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.gen_prompt = ctk.CTkTextbox(f, height=80, wrap="word")
        self.gen_prompt.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.gen_prompt.insert("1.0", "الصق البرومبت هنا أو استخدم زر 'استيراد من البرومبت'")

        ctk.CTkLabel(f, text="محرك التوليد:", font=("Arial", 13)).grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.gen_backend = ctk.CTkComboBox(f, values=GEN_BACKENDS, width=220)
        self.gen_backend.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        self.gen_backend.set("مجاني (توليد محلي)")

        btn_frame = ctk.CTkFrame(f, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=2, pady=5)

        ctk.CTkButton(btn_frame, text="📥 استيراد من البرومبت", command=self.import_prompt, width=180).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🚀 توليد الصورة", command=self.generate_image_thread, width=200).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💾 حفظ الصورة", command=self.save_image, width=150).pack(side="left", padx=5)

        self.image_preview = ctk.CTkLabel(f, text="تظهر المعاينة هنا بعد التوليد", width=400, height=400, fg_color=("gray85", "gray25"), corner_radius=10)
        self.image_preview.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        self.progress_bar = ctk.CTkProgressBar(f, mode="indeterminate")
        self.progress_bar.grid(row=4, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")
        self.progress_bar.grid_remove()

    def import_prompt(self):
        txt = self.prompt_text.get("1.0", "end-1c")
        if txt and "اضغط" not in txt:
            self.gen_prompt.delete("1.0", "end")
            self.gen_prompt.insert("1.0", txt)
            self.set_status("📥 تم استيراد البرومبت")
        else:
            self.set_status("⚠️ لا يوجد برومبت لاستيراده")

    def generate_image_thread(self):
        threading.Thread(target=self._generate_image, daemon=True).start()

    def _generate_image(self):
        prompt = self.gen_prompt.get("1.0", "end-1c").strip()
        if not prompt or prompt == "الصق البرومبت هنا أو استخدم زر 'استيراد من البرومبت'":
            self.set_status("⚠️ البرومبت فارغ")
            return

        backend = self.gen_backend.get()
        api_key = self.cfg.get("leonardo_api_key", "")

        if backend == "Leonardo AI" and not api_key:
            self.set_status("مطلوب مفتاح Leonardo AI API - اختر 'مجاني' بدلاً منه")
            messagebox.showwarning("مفتاح API", "أدخل مفتاح Leonardo AI في الإعدادات أو اختر 'مجاني (توليد محلي)'")
            return

        self.progress_bar.grid()
        self.progress_bar.start()
        self.set_status(f"⏳ جاري التوليد عبر {backend}...")
        try:
            size = self.cfg.get("image_size", 2400)
            img = generate_image(backend, prompt, size, api_key)
            self.generated_image = img
            self.show_preview(img)
            self.set_status(f"تم التوليد بنجاح عبر {backend}")
        except Exception as e:
            self.set_status(f"فشل التوليد: {e}")
            messagebox.showerror("خطأ", f"فشل التوليد:\n{e}")
        finally:
            self.progress_bar.stop()
            self.progress_bar.grid_remove()

    def show_preview(self, img):
        max_size = 400
        resized = resize_to_fit(img, max_size, max_size)
        tk_img = ctk.CTkImage(resized, size=resized.size)
        self.image_preview.configure(image=tk_img, text="")
        self.image_preview.image = tk_img

    def save_image(self):
        if self.generated_image is None:
            self.set_status("⚠️ لا توجد صورة لحفظها")
            return
        out_dir = get_output_dir(self.cfg)
        base = "sticker"
        i = 1
        while os.path.exists(os.path.join(out_dir, f"{base}_{i:03d}.png")):
            i += 1
        fpath = os.path.join(out_dir, f"{base}_{i:03d}.png")
        self.generated_image.save(fpath, "PNG")
        self.set_status(f"💾 تم الحفظ: {fpath}")

    # ─── Tab 3: Background Removal ───────────────────────

    def build_bg_tab(self):
        f = self.tab.tab("✂️ إزالة الخلفية")
        f.grid_columnconfigure(1, weight=1)
        f.grid_rowconfigure(2, weight=1)

        btn_frame = ctk.CTkFrame(f, fg_color="transparent")
        btn_frame.grid(row=0, column=0, columnspan=2, pady=10)

        ctk.CTkButton(btn_frame, text="📂 فتح صورة", command=self.open_image, width=150).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="📥 استيراد من المولد", command=self.import_from_generator, width=180).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="✨ إزالة الخلفية (AI)", command=self.remove_bg_thread, width=200).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💾 حفظ PNG", command=self.save_processed, width=120).pack(side="left", padx=5)

        f.grid_rowconfigure(1, weight=0)
        f.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(f, text="الموديل:", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.bg_model = ctk.CTkComboBox(f, values=["u2net", "u2netp", "silueta"], width=150)
        self.bg_model.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        self.bg_model.set("u2net")

        self.bg_preview = ctk.CTkLabel(f, text="⏳ المعاينة هنا", width=400, height=400, fg_color=("gray85", "gray25"), corner_radius=10)
        self.bg_preview.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        self.bg_progress = ctk.CTkProgressBar(f, mode="indeterminate")
        self.bg_progress.grid(row=3, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")
        self.bg_progress.grid_remove()

    def open_image(self):
        path = filedialog.askopenfilename(
            title="اختر صورة",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp"), ("All", "*.*")]
        )
        if path:
            self.generated_image = Image.open(path).convert("RGBA")
            self.show_bg_preview(self.generated_image)
            self.set_status(f"📂 تم فتح: {os.path.basename(path)}")

    def import_from_generator(self):
        if self.generated_image is None:
            self.set_status("⚠️ لا توجد صورة في المولد. أولاً أنشئ صورة.")
            return
        self.show_bg_preview(self.generated_image)
        self.set_status("📥 تم استيراد الصورة من المولد")

    def show_bg_preview(self, img):
        max_size = 400
        resized = resize_to_fit(img, max_size, max_size)
        tk_img = ctk.CTkImage(resized, size=resized.size)
        self.bg_preview.configure(image=tk_img, text="")
        self.bg_preview.image = tk_img

    def remove_bg_thread(self):
        threading.Thread(target=self._remove_bg, daemon=True).start()

    def _remove_bg(self):
        if self.generated_image is None:
            self.set_status("⚠️ لا توجد صورة")
            return
        model = self.bg_model.get()
        self.bg_progress.grid()
        self.bg_progress.start()
        self.set_status(f"⏳ جاري إزالة الخلفية ({model})...")
        try:
            result = remove_background(self.generated_image, model)
            self.processed_image = result
            self.show_bg_preview(result)
            self.set_status("✅ تمت إزالة الخلفية بنجاح")
        except Exception as e:
            self.set_status(f"❌ فشل: {e}")
        finally:
            self.bg_progress.stop()
            self.bg_progress.grid_remove()

    def save_processed(self):
        if self.processed_image is None:
            self.set_status("⚠️ لا توجد صورة بعد إزالة الخلفية")
            return
        out_dir = get_output_dir(self.cfg)
        base = "sticker_nobg"
        i = 1
        while os.path.exists(os.path.join(out_dir, f"{base}_{i:03d}.png")):
            i += 1
        fpath = os.path.join(out_dir, f"{base}_{i:03d}.png")
        self.processed_image.save(fpath, "PNG")
        self.set_status(f"💾 تم الحفظ: {fpath}")

    # ─── Tab 4: Tags Generator ──────────────────────────

    def build_tags_tab(self):
        f = self.tab.tab("🏷️ توليد Tags")
        f.grid_columnconfigure(1, weight=1)
        f.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(f, text="الفئة:", font=("Arial", 14)).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.tag_category = ctk.CTkComboBox(f, values=list(CATEGORY_TAGS.keys()), width=200)
        self.tag_category.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.tag_category.set("حيوانات")

        ctk.CTkLabel(f, text="كلمات إضافية (اختياري):", font=("Arial", 14)).grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.tag_extra = ctk.CTkEntry(f, placeholder_text="مثال: cat, funny, pink")
        self.tag_extra.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        btn_frame = ctk.CTkFrame(f, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=2, pady=5)

        ctk.CTkButton(btn_frame, text="🏷️ توليد Tags", command=self.generate_tags_action, width=150).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="📋 نسخ الكل", command=self.copy_tags, width=120).pack(side="left", padx=5)

        ctk.CTkLabel(f, text="Tags الناتجة:", font=("Arial", 14)).grid(row=3, column=0, padx=10, pady=(15, 5), sticky="nw")
        self.tags_text = ctk.CTkTextbox(f, wrap="word")
        self.tags_text.grid(row=3, column=1, padx=10, pady=5, sticky="nsew")
        self.tags_text.insert("1.0", "اضغط على 'توليد Tags'...")

        ctk.CTkLabel(f, text="العدد: 0/50", font=("Arial", 11)).grid(row=4, column=1, padx=10, pady=(0, 5), sticky="e")
        self.tags_count = ctk.CTkLabel(f, text="0/50")
        self.tags_count.grid(row=4, column=1, padx=10, pady=(0, 5), sticky="e")

    def generate_tags_action(self):
        cat = self.tag_category.get()
        extra = self.tag_extra.get()
        tags = generate_tags(cat, extra)
        self.tags_text.delete("1.0", "end")
        self.tags_text.insert("1.0", ", ".join(tags))
        self.tags_count.configure(text=f"{len(tags)}/50")
        self.set_status(f"✅ تم توليد {len(tags)} Tag")

    def copy_tags(self):
        txt = self.tags_text.get("1.0", "end-1c").strip()
        if txt and "اضغط" not in txt:
            self.clipboard_clear()
            self.clipboard_append(txt)
            self.set_status("📋 تم نسخ Tags")

    # ─── Tab 5: Redbubble Upload ──────────────────────

    def build_upload_tab(self):
        f = self.tab.tab("📤 رفع لـ Redbubble")
        f.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(f, text="🖼️ الصورة المرفوعة:", font=("Arial", 14)).grid(row=0, column=0, padx=10, pady=10, sticky="w")

        file_btn_frame = ctk.CTkFrame(f, fg_color="transparent")
        file_btn_frame.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkButton(file_btn_frame, text="📂 اختيار ملف", command=self.upload_select_file, width=150).pack(side="left", padx=5)
        ctk.CTkButton(file_btn_frame, text="📥 استخدام الصورة الحالية", command=self.upload_use_current, width=200).pack(side="left", padx=5)

        self.upload_file_label = ctk.CTkLabel(f, text="لم يتم اختيار ملف", fg_color=("gray85", "gray25"), corner_radius=5, padx=10, pady=5)
        self.upload_file_label.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(f, text="🏷️ عنوان التصميم:", font=("Arial", 14)).grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.upload_title = ctk.CTkEntry(f, placeholder_text="مثال: Cute Kawaii Cat Sticker")
        self.upload_title.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(f, text="🏷️ Tags (مفصولة بفواصل):", font=("Arial", 14)).grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.upload_tags = ctk.CTkTextbox(f, height=80, wrap="word")
        self.upload_tags.grid(row=3, column=1, padx=10, pady=10, sticky="ew")
        self.upload_tags.insert("1.0", "cute sticker, kawaii sticker, aesthetic sticker, laptop sticker, cute art")

        ctk.CTkButton(f, text="📥 استيراد Tags من المولد", command=self.upload_import_tags, width=220).grid(row=4, column=1, padx=10, pady=5, sticky="w")

        action_frame = ctk.CTkFrame(f, fg_color="transparent")
        action_frame.grid(row=5, column=0, columnspan=2, pady=15)

        ctk.CTkButton(action_frame, text="🔑 تسجيل الدخول إلى Redbubble", command=self.rb_login_thread, width=250, fg_color="green", hover_color="darkgreen").pack(side="left", padx=5)
        ctk.CTkButton(action_frame, text="🚀 رفع التصميم", command=self.rb_upload_thread, width=200, fg_color="orange", hover_color="darkorange", text_color="black").pack(side="left", padx=5)

        self.rb_status = ctk.CTkTextbox(f, height=150, wrap="word", state="disabled")
        self.rb_status.grid(row=6, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.rb_logged_in = False
        self.upload_file_path = None

    def upload_select_file(self):
        path = filedialog.askopenfilename(
            title="اختر صورة PNG للرفع",
            filetypes=[("PNG Images", "*.png"), ("All", "*.*")]
        )
        if path:
            self.upload_file_path = path
            self.upload_file_label.configure(text=f"✅ {os.path.basename(path)}")
            auto_title = os.path.splitext(os.path.basename(path))[0].replace("_", " ").replace("-", " ").title()
            self.upload_title.delete(0, "end")
            self.upload_title.insert(0, auto_title)

    def upload_use_current(self):
        img = self.processed_image or self.generated_image
        if img is None:
            self.set_status("⚠️ لا توجد صورة حالية")
            return
        out_dir = get_output_dir(self.cfg)
        temp_path = os.path.join(out_dir, "_temp_upload.png")
        img.save(temp_path, "PNG")
        self.upload_file_path = temp_path
        self.upload_file_label.configure(text="✅ الصورة الحالية (مؤقت)")

    def upload_import_tags(self):
        txt = self.tags_text.get("1.0", "end-1c").strip()
        if txt and "اضغط" not in txt:
            self.upload_tags.delete("1.0", "end")
            self.upload_tags.insert("1.0", txt)
            self.set_status("📥 تم استيراد Tags")

    def rb_log(self, msg):
        safe = msg.encode("utf-8", errors="replace").decode("utf-8", errors="replace")
        try:
            self.rb_status.configure(state="normal")
            self.rb_status.insert("end", f"> {safe}\n")
            self.rb_status.see("end")
            self.rb_status.configure(state="disabled")
        except:
            pass
        self.set_status(safe)

    def rb_login_thread(self):
        threading.Thread(target=self._rb_login, daemon=True).start()

    def _rb_login(self):
        username = self.cfg.get("rb_username", "")
        password = self.cfg.get("rb_password", "")
        self.uploader = RedbubbleUploader(username, password, headless=False, status_callback=self.rb_log)
        self.rb_log("🔑 جاري فتح المتصفح...")
        self.rb_log("💡 إذا طلب CAPTCHA - سجل دخول يدوياً في المتصفح")
        ok = self.uploader.login()
        if ok:
            self.rb_logged_in = True
            self.rb_log("✅ جاهز للرفع!")
        else:
            self.rb_log("❌ فشل تسجيل الدخول (انتهت المهلة)")

    def rb_upload_thread(self):
        threading.Thread(target=self._rb_upload, daemon=True).start()

    def _rb_upload(self):
        if not self.rb_logged_in or not hasattr(self, "uploader") or self.uploader is None:
            self.rb_log("⚠️ يجب تسجيل الدخول أولاً")
            return
        if not self.upload_file_path or not os.path.exists(self.upload_file_path):
            self.rb_log("⚠️ لم يتم اختيار صورة")
            return
        title = self.upload_title.get().strip()
        if not title:
            title = "Cute Kawaii Sticker"
        tags_text = self.upload_tags.get("1.0", "end-1c").strip()
        tags = [t.strip() for t in tags_text.split(",") if t.strip()]

        self.rb_log("🚀 جاري رفع التصميم...")
        ok = self.uploader.upload(self.upload_file_path, title, tags)
        if ok:
            self.rb_log("✅ تم الرفع بنجاح!")
        else:
            self.rb_log("❌ فشل الرفع")

    # ─── Tab 6: Settings ───────────────────────────────

    def build_settings_tab(self):
        f = self.tab.tab("⚙️ الإعدادات")
        f.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(f, text="مفاتيح API", font=("Arial", 18, "bold")).grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 5), sticky="w")

        ctk.CTkLabel(f, text="🔑 Leonardo AI API Key:", font=("Arial", 13)).grid(row=1, column=0, padx=10, pady=8, sticky="w")
        self.leo_key = ctk.CTkEntry(f, placeholder_text="أدخل المفتاح هنا")
        self.leo_key.grid(row=1, column=1, padx=10, pady=8, sticky="ew")
        self.leo_key.insert(0, self.cfg.get("leonardo_api_key", ""))

        ctk.CTkLabel(f, text="🔑 OpenAI API Key:", font=("Arial", 13)).grid(row=2, column=0, padx=10, pady=8, sticky="w")
        self.oa_key = ctk.CTkEntry(f, placeholder_text="أدخل المفتاح هنا (للبوت الذكي)")
        self.oa_key.grid(row=2, column=1, padx=10, pady=8, sticky="ew")
        self.oa_key.insert(0, self.cfg.get("openai_api_key", ""))

        ctk.CTkLabel(f, text="حساب Redbubble", font=("Arial", 18, "bold")).grid(row=3, column=0, columnspan=2, padx=10, pady=(20, 5), sticky="w")

        ctk.CTkLabel(f, text="👤 اسم المستخدم:", font=("Arial", 13)).grid(row=4, column=0, padx=10, pady=8, sticky="w")
        self.rb_username = ctk.CTkEntry(f, placeholder_text="أدخل اسم مستخدم Redbubble")
        self.rb_username.grid(row=4, column=1, padx=10, pady=8, sticky="ew")
        self.rb_username.insert(0, self.cfg.get("rb_username", ""))

        ctk.CTkLabel(f, text="🔑 كلمة المرور:", font=("Arial", 13)).grid(row=5, column=0, padx=10, pady=8, sticky="w")
        self.rb_pass = ctk.CTkEntry(f, placeholder_text="أدخل كلمة مرور Redbubble", show="*")
        self.rb_pass.grid(row=5, column=1, padx=10, pady=8, sticky="ew")
        self.rb_pass.insert(0, self.cfg.get("rb_password", ""))

        ctk.CTkLabel(f, text="الإعدادات العامة", font=("Arial", 18, "bold")).grid(row=6, column=0, columnspan=2, padx=10, pady=(20, 5), sticky="w")

        ctk.CTkLabel(f, text="حجم الصورة (px):", font=("Arial", 13)).grid(row=7, column=0, padx=10, pady=8, sticky="w")
        self.img_size = ctk.CTkComboBox(f, values=["1024", "1280", "1920", "2400", "4096"], width=150)
        self.img_size.grid(row=7, column=1, padx=10, pady=8, sticky="w")
        self.img_size.set(str(self.cfg.get("image_size", 2400)))

        ctk.CTkLabel(f, text="مجلد الحفظ:", font=("Arial", 13)).grid(row=8, column=0, padx=10, pady=8, sticky="w")
        out_dir_frame = ctk.CTkFrame(f, fg_color="transparent")
        out_dir_frame.grid(row=8, column=1, padx=10, pady=8, sticky="ew")
        self.out_dir = ctk.CTkEntry(out_dir_frame, placeholder_text="مسار...")
        self.out_dir.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.out_dir.insert(0, self.cfg.get("output_dir", ""))
        ctk.CTkButton(out_dir_frame, text="📂", width=40, command=self.browse_output).pack(side="right")

        ctk.CTkButton(f, text="💾 حفظ الإعدادات", command=self.save_settings, width=200, height=40).grid(row=9, column=0, columnspan=2, pady=20)

        info_text = (
            "📌 كيفية الحصول على المفاتيح:\n"
            "• Leonardo AI: app.leonardo.ai → Account → API Key\n"
            "• OpenAI: platform.openai.com → API Keys"
        )
        ctk.CTkLabel(f, text=info_text, font=("Arial", 12), fg_color=("gray80", "gray30"), corner_radius=8, justify="left").grid(
            row=10, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

    def browse_output(self):
        d = filedialog.askdirectory(title="اختر مجلد الحفظ")
        if d:
            self.out_dir.delete(0, "end")
            self.out_dir.insert(0, d)

    def save_settings(self):
        self.cfg["leonardo_api_key"] = self.leo_key.get()
        self.cfg["openai_api_key"] = self.oa_key.get()
        self.cfg["rb_username"] = self.rb_username.get()
        self.cfg["rb_password"] = self.rb_pass.get()
        try:
            self.cfg["image_size"] = int(self.img_size.get())
        except ValueError:
            self.cfg["image_size"] = 2400
        self.cfg["output_dir"] = self.out_dir.get()
        save_config(self.cfg)
        self.set_status("💾 تم حفظ الإعدادات")

# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    app = RedbubbleApp()
    app.protocol("WM_DELETE_WINDOW", lambda: (getattr(app, "uploader", None) and app.uploader.close(), app.destroy()))
    app.mainloop()
