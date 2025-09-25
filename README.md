# 📚 HWVerdict Bot

**HWVerdict Bot** is a Telegram bot designed for automated checking and grading of student homework assignments. It allows instructors to review submissions against predefined criteria, assign verdicts (e.g., "Accepted", "Needs Revision", "Rejected"), and provide feedback—while students receive instant notifications and results directly in Telegram.

---

## 🚀 Key Features

- 📤 Accept homework submissions from students via Telegram  
- ✅ Support for both automated and manual grading  
- 📝 Instructors can add comments and assign verdicts  
- 🔐 Role-based access: students and instructors  
- 📊 Easy integration with external grading systems (e.g., test runners, static code analyzers)  
- 📬 Real-time notifications about submission status

---

## 🛠 Technologies Used

- **Language**: Python 3.x  
- **Framework**: `python-telegram-bot` 
- **Database**: SQLite / PostgreSQL (depending on deployment)  
- **Architecture**: Modular design with separated logic for bot handling, message processing, and assignment evaluation

---

## 📦 Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/Vorobyov322/hwverdict-bot.git
cd hwverdict-bot
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure the bot
Create a .env file in the project root with the following variables:
```bash
BOT_TOKEN=your_bot_token_from_BotFather
ADMIN_USER_ID=your_telegram_user_id  # used to grant admin privileges
DATABASE_URL=sqlite:///hwverdict.db  # or another database URL (e.g., PostgreSQL)
```

### 5. Run the bot
```bash
python bot.py
```
