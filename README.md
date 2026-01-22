# 🚗 Vehicle Rental Web Application

A comprehensive web-based vehicle rental system built with Flask, implementing MVC architecture and role-based access control.

## 📋 Features

### User Roles
- **Individual Users**: 10% discount for 7+ day rentals
- **Corporate Users**: Fixed 15% discount on all rentals
- **Staff Users**: Full administrative privileges

### Core Functionality
- ✅ User authentication with password hashing
- ✅ Vehicle browsing with search and filter
- ✅ Real-time rental availability checking
- ✅ Multi-user rental management
- ✅ Rental history tracking
- ✅ Staff analytics dashboard
- ✅ Data persistence with pickle

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Navigate to project directory:**
   ```bash
   cd vehicle_rental_web
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python run.py
   ```

4. **Access the application:**
   Open your browser and go to: `http://127.0.0.1:5000`

### Demo Accounts

The system comes pre-loaded with demo accounts:

**Staff Account:**
- User ID: `staff001`
- Password: `admin123`

**Corporate User:**
- User ID: `C001`
- Password: `password123`

**Individual User:**
- User ID: `I001`
- Password: `password123`

## 📁 Project Structure

```
vehicle_rental_web/
├── app/
│   ├── models/              # Data models (Vehicle, User, etc.)
│   ├── controllers/         # Route handlers (auth, user, staff)
│   ├── views/
│   │   ├── templates/       # HTML templates
│   │   └── static/          # CSS, JS, images
│   └── utils/               # Helper functions & decorators
├── data/                    # Pickle data files
├── config.py                # Application configuration
├── run.py                   # Application entry point
└── requirements.txt         # Python dependencies
```

## 🎯 Usage Guide

### For Individual/Corporate Users:
1. Login with your credentials
2. Browse available vehicles
3. Select a vehicle and choose rental dates
4. Confirm rental (cost calculated with your discount)
5. Return vehicle when done

### For Staff:
1. Login with staff credentials
2. Manage vehicles (add/remove)
3. Manage users (add/remove)
4. View all rental records
5. Access analytics dashboard

## 💾 Data Persistence

All data is automatically saved to `data/rental_data.pkl`:
- Saves after every operation (add, rent, return)
- Loads automatically on startup
- Backup recommended for production use

## 🛠️ Development

### Project follows MVC architecture:
- **Model**: Business logic and data structures
- **View**: HTML templates and UI
- **Controller**: Route handlers and request processing

### Key Technologies:
- **Backend**: Flask 3.0, Python 3.8+
- **Frontend**: HTML5, CSS3, JavaScript
- **Data**: Pickle serialization
- **Security**: Werkzeug password hashing

## 📝 Assignment Requirements Met

✅ Multi-user login with role-based access  
✅ Vehicle search and filtering  
✅ Rental/return processing  
✅ Rental history tracking  
✅ Staff management features  
✅ Analytics dashboard  
✅ Data persistence with pickle  
✅ MVC architecture  
✅ OOP principles throughout  
✅ Clean, documented code  

## 🔒 Security Features

- Password hashing with Werkzeug
- Session-based authentication
- Role-based access control
- Protected routes with decorators
- Input validation

## 📊 Next Steps

Phase 3-7 features (to be implemented):
- Vehicle images upload
- Advanced filtering
- Invoice generation
- Overdue tracking
- Early return processing
- Enhanced analytics
- Responsive mobile design

## 📞 Support

For issues or questions, please refer to the codebase documentation or contact the development team.

---

**Note**: This is an educational project. For production use, replace pickle with a proper database (PostgreSQL/MySQL) and implement additional security measures.
