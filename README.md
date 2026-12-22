# 🌱 FoodBridge – Connecting Food Donors with NGOs

## About the Project

FoodBridge is a web-based food donation platform designed to reduce food wastage by connecting food donors with NGOs and recipient organizations.

The platform allows donors to share information about surplus food and enables registered recipients to discover and request available food donations. FoodBridge aims to make food redistribution easier, faster, and more organized.

## 🎯 Objectives

- Reduce food wastage by encouraging food donations.
- Connect food donors with NGOs and recipient organizations.
- Make surplus food easily accessible to people in need.
- Provide a simple and user-friendly donation management platform.
- Promote sustainable food consumption and social responsibility.

## ✨ Features

### Donor
- Register and log in as a donor.
- Add food donations.
- Provide food details, quantity, category, and pickup location.
- Set collection deadlines.
- Manage food donation requests.

### Recipient (NGO)
- Register and log in as a recipient.
- View available food donations.
- Search food donations by name.
- Filter donations by food category.
- Filter donations by pickup location.
- Request available food donations.

### General
- Role-based user access.
- User authentication.
- Simple and responsive interface.
- Food availability management.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML | Web page structure |
| CSS | Styling and design |
| SQLite | Database management |
| Git & GitHub | Version control |

## 📂 Project Structure

```text
FoodBridge/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── donor_dashboard.html
│   ├── recipient_dashboard.html
│   ├── add_donation.html
│   └── donation_requests.html
│
└── static/
    └── css/
        └── style.css
```

## ⚙️ Installation and Setup

**Step 1: Clone the repository**

```bash
git clone https://github.com/SaranyaB16/FoodBridge.git
```

**Step 2: Navigate to the project directory**

```bash
cd FoodBridge
```

**Step 3: Create a virtual environment**

```bash
python3 -m venv venv
```

**Step 4: Activate the virtual environment**

For macOS/Linux:

```bash
source venv/bin/activate
```

**Step 5: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 6: Run the application**

```bash
python3 app.py
```

**Step 7: Open in your browser**

```text
http://127.0.0.1:5000/
```

## 🔄 How FoodBridge Works

1. Donors register and log in to the platform.
2. Donors add details about surplus food available for donation.
3. NGOs or recipients log in to explore available donations.
4. Recipients search and filter donations based on their requirements.
5. Recipients submit a request for the required food.
6. Donors can manage incoming donation requests.

## 🌍 Impact

FoodBridge contributes towards reducing food waste and improving food accessibility by creating a connection between people and organizations willing to donate surplus food and those who need it.

## 🚀 Future Enhancements

- Real-time notifications for donation requests.
- Google Maps integration for pickup locations.
- Food expiry tracking and alerts.
- Email and SMS notifications.
- Admin dashboard and analytics.
- Online verification of registered NGOs.

## 👩‍💻 Developed By

**Saranya Bhaskaran**

GitHub: [SaranyaB16](https://github.com/SaranyaB16)

---

*FoodBridge – Share Food, Spread Smiles, Reduce Waste. 🌱*
