# 🐊 Crocodile Bot

### Guess the word. Explain it. Win together.

A multiplayer word-guessing game for Telegram groups, inspired by the classic game **Crocodile**.

Players take turns explaining words while their teammates try to guess them before time runs out!

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python"/>
&#x20; \<img src="[https://img.shields.io/badge/aiogram-3-26A5E4?style=for-the-badge&logo=telegram&logoColor=white](https://img.shields.io/badge/aiogram-3-26A5E4?style=for-the-badge\&logo=telegram\&logoColor=white)" alt="aiogram"/>
&#x20; \<img src="[https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white](https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge\&logo=sqlite\&logoColor=white)" alt="SQLite"/>
\</p>

---

## 🎮 About the Game

**Crocodile Bot** brings the classic word-guessing game directly into Telegram group chats.

One player becomes the host and explains a secret word without saying it directly. The other players try to guess the word.

Simple rules, exciting rounds and plenty of fun with friends!

## ✨ Features

- 🎯 **Multiplayer gameplay** — play with friends in Telegram groups.
- 🎤 **Host system** — players can become the host.
- ⏱️ **Timed rounds** — keep the game moving.
- 📚 **Large word database** — hundreds of thousands of words.
- 💾 **Persistent game sessions** — game data is stored in SQLite.
- 🔄 **Game recovery** — restore active games after a bot restart.
- 🛑 **Game management** — stop active games when needed.

## 🛠️ Tech Stack

| Technology  | Purpose                          |
| :---------- | :------------------------------- |
| Python 3.13 | Main programming language        |
| aiogram 3   | Telegram Bot API framework       |
| SQLite      | Persistent data storage          |
| aiosqlite   | Asynchronous database operations |

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/ZimRem1/CrocodileBot.git
cd CrocodileBot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows**

```bash
.venv\Scripts\activate
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
BOT_TOKEN=your_telegram_bot_token
```

Replace `your_telegram_bot_token` with your bot token from [@BotFather](https://t.me/BotFather).

### 5. Run the bot

```bash
python bot.py
```

## ⚙️ Project Structure

```text
CrocodileBot/
│
├── data/
│   └── words.txt
│
├── handlers/
│   ├── ...
│
├── database/
│   └── ...
│
├── .env
├── .gitignore
├── bot.py
├── requirements.txt
└── README.md
```

*The structure above is illustrative; adjust it to match the actual repository.*

## 🤖 Try the Bot

\<p align="center">   \<a href="[https://t.me/CrocoGameRobot](https://t.me/CrocoGameRobot)">     \<img src="[https://img.shields.io/badge/Play%20Now-Open%20in%20Telegram-2AABEE?style=for-the-badge&logo=telegram&logoColor=white](https://img.shields.io/badge/Play%20Now-Open%20in%20Telegram-2AABEE?style=for-the-badge\&logo=telegram\&logoColor=white)" alt="Play in Telegram"/>   \</a> \</p>

**Start playing:** [@CrocoGameRobot](https://t.me/CrocoGameRobot)

## 👨‍💻 Author

Created by [**ZimRem1**](https://github.com/ZimRem1)

---

\<p align="center">
&#x20; Made with ❤️ and Python 🐍
\</p>
