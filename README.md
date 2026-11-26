<p align="center">
  <img src="assets/banner.svg" alt="Antigravity Remote Bridge Banner" width="100%">
</p>

<p align="center">
  <strong>Control and monitor Google Antigravity IDE on your laptop remotely from your smartphone via Telegram.</strong>
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Version"></a>
  <a href="https://microsoft.com/windows"><img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows Platform"></a>
  <a href="https://core.telegram.org/bots/api"><img src="https://img.shields.io/badge/Telegram-Bot%20API-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram Bot API"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge" alt="MIT License"></a>
</p>

<p align="center">
  <a href="#english">🇬🇧 English</a> •
  <a href="#russian">🇷🇺 Русский</a> •
  <a href="#features">✨ Features</a> •
  <a href="#quick-start">🚀 Quick Start</a> •
  <a href="#comparison">⚖️ Comparison</a> •
  <a href="#roadmap">🗺️ Roadmap</a>
</p>

---

<a name="english"></a>
## 🇬🇧 English Overview

**Antigravity Remote Bridge** connects your smartphone to **Google Antigravity IDE** on your Windows laptop through an explicitly configured Telegram User ID allowlist.

Step away from your desk while your agent is coding: send prompts, receive live screenshot feedback of generated code, check your laptop's battery and CPU load, and execute shell diagnostics — all through a private, secured Telegram bot.

<a name="features"></a>
### ✨ Key Features

* 📱 **Remote Prompting:** Type code, instructions, or refactoring tasks on your phone; the bridge brings Antigravity to the foreground, pastes via Unicode clipboard, and presses Enter.
* 📸 **Live Screenshot Feedback:** Automatically captures your laptop's screen after sending a prompt and replies with an image in Telegram so you see the agent's work in real time.
* 🔋 **Laptop Health Monitoring (`/status`):** Monitor battery charge percentage, AC power status, CPU usage, RAM utilization, and free disk space.
* 🔒 **Explicit Authorization:** Only configured Telegram User IDs can use the bridge. An empty allowlist denies all access. PowerShell execution is disabled by default.
* ⚡ **Firewall & NAT Friendly:** Works on any Wi-Fi or mobile network using outbound Telegram Long Polling — no static IP, port-forwarding, or ngrok required.

<a name="comparison"></a>
### ⚖️ Why Antigravity Remote Bridge?

The bridge uses native Win32 clipboard input and outbound Telegram polling.
It includes battery, CPU, RAM and disk telemetry without a browser automation runtime.
GUI input requires an unlocked, interactive Windows desktop and the IDE chat input
to be selected beforehand. A screenshot after sending is a delivery check, not a
signal that the coding task has finished. Agent Mode is experimental and requires
a separately installed compatible SDK.

<a name="quick-start"></a>
### 🚀 3-Minute Quick Start

```text
📱 Smartphone (Telegram) ──[Long Polling]──▶ 💻 Laptop (run.bat) ────▶ 🤖 Antigravity IDE
```

#### 1. Create your Telegram Bot
1. Open [@BotFather](https://t.me/BotFather) on Telegram and send `/newbot`.
2. Follow prompts to name your bot and copy the **HTTP API Token** (e.g. `123456789:ABCdefGhIJK...`).

#### 2. Configure
Copy `config.example.json` to `config.json` and paste your token:
```json
{
  "telegram_bot_token": "YOUR_TELEGRAM_BOT_TOKEN_HERE",
  "allowed_chat_ids": [],
  "enable_exec": false,
  "mode": "gui",
  "antigravity_window_title": "Antigravity",
  "auto_screenshot_after_send": true,
  "screenshot_delay_seconds": 2.0
}
```
Send `/start` to your bot to see your Telegram User ID in the access-denied reply.
Add that numeric ID to `allowed_chat_ids`, for example `[123456789]`, and restart.
An empty list blocks everyone; sending a message never claims ownership.
Run `install.bat` to install dependencies before first launch.

Before sending prompts, select the IDE chat input locally. If multiple windows
match, set `antigravity_window_title` to a unique title substring and restart.
The bridge will not fall back to another IDE when the target is missing.

#### 3. Run
Double-click **`run.bat`** (or execute `python bot.py`).  
Open your bot in Telegram on your phone and press **`/start`**!

---

### ⌨️ Command Reference

| Button / Command | Action |
| :--- | :--- |
| **Any text message** | Pastes text into the Antigravity chat input and submits (`Enter`). |
| **📷 Screen (`/screen`)** | Captures a live full-screen screenshot of your laptop. |
| **💻 Status (`/status`)** | Displays battery (%), charging state, CPU %, RAM %, and Disk C: space. |
| **🔄 Switch Mode (`/mode`)** | Toggles between `GUI` (IDE window) and `AGENT` (Python SDK). |
| **`/windows`** | Lists all detected Antigravity and IDE windows on the desktop. |
| **`/exec <command>`** | Executes PowerShell only when `enable_exec` is explicitly `true`; disabled by default. |

---

<a name="russian"></a>
## 🇷🇺 Описание на русском

**Antigravity Remote Bridge** — легковесный мост для удаленного управления **Google Antigravity IDE** со смартфона через **Telegram**.

### ✨ Возможности

* 📱 **Удаленная отправка задач:** Любой текст или код со смартфона вставляется в активное окно Antigravity IDE и запускается нажатием `Enter`.
* 📸 **Скриншот ответа на телефон:** После отправки задачи бот делает снимок экрана и присылает фото прямо в диалог Telegram.
* 🔋 **Контроль батареи и железа (`/status`):** Мониторинг уровня заряда аккумулятора, питания от сети, загрузки процессора и оперативной памяти.
* 🔒 **Явное разрешение доступа:** Отправьте `/start`, узнайте свой ID из отказа в доступе, добавьте его числом в `allowed_chat_ids` на ноутбуке и перезапустите бот. Пустой список запрещает доступ всем. `/exec` отключён по умолчанию; включается через `"enable_exec": true`.
* ⚡ **Работа за NAT и роутерами:** Бот слушает серверы Telegram через Long Polling — белый IP-адрес или проброс портов не требуются.

---

### 💡 Как настроить работу с закрытой крышкой

Чтобы ноутбук не засыпал, пока вы управляете им с телефона:
1. Нажмите `Win + R` → введите `control powercfg.cpl`.
2. В левой колонке нажмите **«Действие при закрытии крышки»**.
3. Для пункта **«При закрытии крышки: От сети»** установите **«Действие не требуется»**.

---

### Tests and update notes

Run `python -m unittest discover -s tests -v` from the repository root.
Windows CI runs the suite on Python 3.10 and 3.14. Tests cover authorization,
GUI focus rejection, ambiguous windows, shell exit codes, Telegram rate limiting,
Markdown fallback and screenshot cleanup. Telegram and GUI end-to-end behavior
requires a separate configured bot and an interactive IDE session.

Existing authorized IDs remain valid after updating. If your list is empty,
configure it explicitly. To keep using `/exec`, explicitly set `enable_exec` to
`true`. Window activation is checked before paste, but the bridge does not yet
identify the focused chat widget; keep the chat input selected. Closing the lid
does not bypass Windows screen locking or sleep settings.

<a name="roadmap"></a>
## 🗺️ Roadmap & Planned Features

- [x] Native Win32 window focus & Unicode clipboard injection
- [x] Instant screenshot feedback
- [x] Laptop battery & hardware diagnostics
- [x] Zero-config Telegram ID authorization
- [ ] 🎙️ **Voice Prompts:** Send voice notes in Telegram and transcribe via Whisper / Gemini API
- [ ] 🔘 **Inline Approval Buttons:** One-tap `[Approve]` / `[Reject]` for Antigravity terminal execution dialogs
- [ ] 💬 **Discord & Slack Adapters:** Support additional messenger protocols

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/TEMASHOOTER/antigravity-telegram-bridge/issues).

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.
