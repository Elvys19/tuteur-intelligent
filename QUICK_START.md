# Tuteur Intelligent - Quick Start Guide

## Prerequisites
- Python 3.8+ (Backend)
- Node.js 14+ (Frontend)
- pip and npm installed

---

## 🚀 Quick Start

### Step 1: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies (if not already installed)
pip install django djangorestframework django-cors-headers djangorestframework-simplejwt python-dotenv

# Apply database migrations
python manage.py migrate

# Create admin user (optional)
python manage.py createsuperuser

# Seed curriculum data (if available)
python manage.py seed_curriculum

# Start the development server
python manage.py runserver
```

Backend will be available at: **http://localhost:8000/api/**

---

### Step 2: Frontend Setup

```bash
# In a new terminal, navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start the development server
npm start
```

Frontend will be available at: **http://localhost:3000/**

---

## 🧪 Testing the Features

### 1. **User Authentication**
- Navigate to http://localhost:3000/register
- Create a new account
- You'll automatically get ROLE_ELEVE (Student role)
- Login with your credentials

### 2. **View Dashboard**
- Go to http://localhost:3000/app
- See enhanced dashboard with:
  - Stats cards (XP, Streak, Badges)
  - Navigation menu
  - Theme toggle (☀️/🌙)
  - Recommendations section
  - Recent activity

### 3. **User Profile**
- Click on "👤 Profil" in dashboard menu
- View/Edit user information:
  - Full name
  - Class
  - Bio
  - View badges and subject mastery

### 4. **Settings Page**
- Go to http://localhost:3000/settings
- Update profile information
- Toggle notifications
- Change theme (light/dark/auto)
- Customize appearance

### 5. **Admin Panel**
- Login with admin user (if created via createsuperuser)
- Navigate to http://localhost:3000/admin/
- Access admin pages:
  - 📚 **Levels**: Manage education levels (PRIMARY, MIDDLE, HIGH)
  - 📖 **Subjects**: Manage subjects per level
  - ✏️ **Lessons**: Manage courses
  - 🎯 **Exercises**: Manage exercises

### 6. **Dark Mode Testing**
- Click the theme toggle button (☀️/🌙) on dashboard
- Toggle between light and dark modes
- Preference persists on refresh

---

## 🔌 API Test Examples

### Get User Profile with Full Details
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/api/auth/me/
```

Expected Response:
```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "role": "STUDENT",
  "profile": {
    "full_name": "Test User",
    "bio": "My bio",
    "level_name": "Level 1",
    "class_name": "6e A",
    "theme": "auto"
  },
  "gamification": {
    "xp_total": 100,
    "streak_days": 5,
    "badges": []
  },
  "masteries": []
}
```

### Get User Profile Data
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/api/user/profile/
```

### Update User Profile
```bash
curl -X PUT -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "New Name",
    "bio": "Updated bio",
    "class_name": "1ère S",
    "theme": "dark"
  }' \
  http://localhost:8000/api/user/profile/
```

### Admin: List Levels
```bash
curl -H "Authorization: Bearer ADMIN_TOKEN" \
  http://localhost:8000/api/admin/levels/
```

### Admin: Create Level
```bash
curl -X POST -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Level 1",
    "order": 1,
    "category": "PRIMARY"
  }' \
  http://localhost:8000/api/admin/levels/
```

---

## 🎨 Theme Testing

The app supports three theme modes:
1. **Light** (☀️): Bright white backgrounds, dark text
2. **Dark** (🌙): Dark slate backgrounds, light text
3. **Auto**: Follows system preference (default)

### Testing Dark Mode
1. Go to settings page
2. Select "🌙 Sombre" theme
3. Refresh page - theme persists
4. Check browser console → localStorage → look for "theme" key

---

## 📱 Responsive Design Testing

Test on different screen sizes:
- **Mobile** (< 640px): Single column layout
- **Tablet** (640-1024px): 2 column layout
- **Desktop** (> 1024px): 3-4 column layout

Use browser DevTools (F12) to test at different breakpoints.

---

## 🐛 Troubleshooting

### "CORS Error" when connecting frontend to backend
- Ensure backend server is running on http://localhost:8000
- Check CORS_ALLOWED_ORIGINS in `backend/settings.py`
- Should include 'http://localhost:3000'

### "No changes detected" during migration
- Ensure you have proper models in `api/models.py`
- Check that API app is in INSTALLED_APPS
- Try: `python manage.py makemigrations api`

### "Theme not changing in UI"
- Clear browser cache (Ctrl+Shift+Delete)
- Check dark class is being applied to html element
- Verify Tailwind dark mode is enabled in tailwind.config.js

### Admin routes not accessible
- Ensure logged-in user has admin role (ROLE_ADMIN)
- Check user groups via Django admin panel
- Use superuser account as fallback (is_superuser=True)

---

## 📚 File Structure Reference

```
tuteur-intelligent/
├── backend/
│   ├── api/
│   │   ├── models.py          ← UserProfile model
│   │   ├── serializers.py     ← API serializers
│   │   ├── views.py           ← User profile endpoint
│   │   ├── admin_views.py     ← Admin CRUD viewsets
│   │   ├── urls.py            ← API routes
│   │   ├── permissions.py     ← Role-based permissions
│   │   └── migrations/
│   │       └── 0001_initial.py ← UserProfile migration
│   ├── backend/
│   │   ├── settings.py        ← Django configuration
│   │   └── urls.py            ← Project URLs
│   └── manage.py
│
├── frontend/
│   ├── src/
│   │   ├── App.js             ← Updated with ThemeProvider
│   │   ├── context/
│   │   │   ├── AuthContext.js ← Enhanced with user data
│   │   │   └── ThemeContext.js ← NEW: Theme management
│   │   ├── pages/
│   │   │   ├── DashboardPage.js    ← Enhanced with menu
│   │   │   ├── UserProfilePage.js  ← NEW: User profile page
│   │   │   ├── SettingsPage.js     ← Enhanced
│   │   │   ├── AdminDashboardPage.js ← Enhanced
│   │   │   └── admin/
│   │   │       ├── AdminLevelsPage.js   ← NEW
│   │   │       └── AdminSubjectsPage.js ← NEW
│   │   └── components/ui/
│   │       ├── Button.jsx      ← Enhanced
│   │       ├── Card.jsx        ← Enhanced
│   │       ├── StatCard.jsx    ← NEW
│   │       └── MenuButton.jsx  ← NEW
│   └── package.json
│
└── IMPLEMENTATION_SUMMARY.md ← Detailed documentation
```

---

## ✅ Features Checklist

- [x] Enhanced Dashboard with menu
- [x] User Profile page
- [x] Settings with theme selection
- [x] Dark mode support
- [x] UserProfile model with full info
- [x] Admin CRUD for Levels
- [x] Admin CRUD for Subjects
- [x] Admin CRUD for Lessons (existing)
- [x] Admin CRUD for Exercises (existing)
- [x] Role-based permissions
- [x] Gamification integration
- [x] Progress tracking integration
- [x] Duolingo-style components
- [x] Responsive design
- [x] Dark mode CSS classes

---

## 🔐 Admin User Setup

Create an admin user to test admin features:

```bash
python manage.py createsuperuser
# Follow prompts to create username, email, password

# Then go to Django admin:
# http://localhost:8000/admin/
# Login and assign ROLE_ADMIN to your user group
```

---

## 📝 Notes

- All user data is automatically synchronized between frontend and backend
- Theme preference is saved in localStorage AND database UserProfile
- Dark mode uses Tailwind's `dark:` classes
- Component styling follows Duolingo's education-first design principles
- All API endpoints are JWT-protected except `/auth/register/` and `/auth/login/`

---

## 🎓 Learning Resources

- [Django DRF Documentation](https://www.django-rest-framework.org/)
- [React Router Documentation](https://reactrouter.com/)
- [Tailwind CSS Dark Mode](https://tailwindcss.com/docs/dark-mode)
- [JWT Authentication](https://django-rest-framework-simplejwt.readthedocs.io/)

---

**Happy Learning! 🚀**

For detailed documentation, see `IMPLEMENTATION_SUMMARY.md`
