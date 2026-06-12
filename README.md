# 🎨 Redbubble AI Designer

**AI-powered sticker designer + auto-uploader for Redbubble | مصمم ستيكرات ذكي مع رفع تلقائي**

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)

---

## ✨ Features | المميزات

| English | العربية |
|---------|---------|
| AI prompt generator (OpenAI or random) | توليد أوصاف تصاميم بالذكاء الاصطناعي |
| Image generation (Leonardo AI or local PIL) | توليد الصور بـ Leonardo AI أو محلياً |
| Background removal (AI-powered, local) | إزالة الخلفية بالذكاء الاصطناعي محلياً |
| SEO tag generator (up to 50 tags) | توليد Tags متوافقة مع SEO |
| Auto-upload to Redbubble via Selenium | رفع تلقائي إلى Redbubble |
| Cookie-based session persistence | حفظ جلسة المتصفح للاستخدام المتكرر |
| Arabic UI | واجهة كاملة بالعربية |
| Completely FREE option (no API keys needed) | خيار مجاني كامل بدون أي مفاتيح |

## 📋 Requirements | المتطلبات

- Python 3.10+
- Chrome browser
- Internet connection

## 🚀 Quick Start | التشغيل السريع

```bash
git clone https://github.com/YOUR_USERNAME/redbubble-ai-designer.git
cd redbubble-ai-designer
pip install -r requirements.txt
python redbubble_designer.py
```

## 🖥️ Screens | واجهة التطبيق

The app has 6 tabs | التطبيق يحتوي على 6 تبويبات:

1. **🤖 Prompt Generator** — Generate or AI-craft prompts
2. **🎨 Image Generator** — Create stickers (Free local or Leonardo AI)
3. **✂️ Background Remover** — Remove backgrounds with AI
4. **🏷️ Tag Generator** — Generate SEO-optimized tags
5. **📤 Redbubble Upload** — Login & auto-upload
6. **⚙️ Settings** — API keys, Redbubble account, paths

## 🔧 Workflow | سير العمل

```
Choose category → Generate prompt → Generate image → Remove BG → Save PNG → Copy Tags → Upload
```

## 🔑 API Keys (Optional)

| Service | Required For | Free Tier |
|---------|-------------|-----------|
| **Leonardo AI** | Better image generation | 150 credits/day |
| **OpenAI** | AI prompt generation | $5 free credits |
| **None** | Local generation works! | ✅ Always free |

## 📁 Project Structure | هيكل المشروع

```
redbubble-ai-designer/
├── redbubble_designer.py    # Main GUI application
├── redbubble_uploader.py    # Selenium auto-uploader
├── redbubble_guide.md       # Full project guide (Arabic)
├── requirements.txt         # Python dependencies
└── output/                  # Generated stickers
```

## ⚠️ Security Note

`config.json` contains your API keys and Redbubble password. It is excluded from git by default. **Never commit it.**

## 📄 License

MIT — Free to use, modify, and share.

---

*Made with ❤️ for the Arabic-speaking creator community*
