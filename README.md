# 🏆 UrsStore Bot - Telegram Prepaid Card Sales Bot

**Professional bot for selling prepaid cards issued by authorized financial institution.**

## 🏧 Features

- ✅ Multiple card tiers (CLASSIC, GOLD/PLATINUM, BLACK/INFINITE)
- ✅ User account management
- ✅ Balance and points system
- ✅ Support ticket system
- ✅ Payment processing integration
- ✅ Admin panel
- ✅ Secure database with PostgreSQL
- ✅ Professional UI with inline keyboards

## 📋 Requirements

- Python 3.11+
- PostgreSQL 13+
- Telegram Bot Token
- Payment Gateway API credentials
- Financial Institution API credentials

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Knmodz/Qualquq.git
cd Qualquq
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 5. Setup database

```bash
# With Docker Compose
docker-compose up -d postgres

# Or use your PostgreSQL instance
```

### 6. Run bot

```bash
python main.py
```

## 🐳 Docker Deployment

```bash
docker-compose up -d
```

## 📚 Project Structure

```
.
├── src/
│   ├── handlers/          # Command and callback handlers
│   ├── models/            # Database models
│   ├── database/          # Database operations
│   ├── utils/             # Utility functions
│   ├── keyboards.py       # Keyboard layouts
│   └── config.py          # Configuration
├── main.py                # Entry point
├── requirements.txt       # Dependencies
├── Dockerfile             # Docker configuration
└── docker-compose.yml     # Docker Compose configuration
```

## 🔐 Security

- Environment variables for sensitive data
- Hashed CVV storage
- Admin access control
- User authentication
- Transaction logging

## ☎️ Support

For technical support: @KUSHHSUPORTE

## 📄 License

Private Project - All rights reserved

## ⚠️ Legal Notice

This bot must only be used with prepaid cards issued by authorized financial institutions complying with all Brazilian financial regulations and Central Bank requirements.