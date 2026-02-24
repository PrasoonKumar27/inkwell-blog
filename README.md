# ✒ Inkwell Blog

A full-featured blog platform built with Flask, featuring a sleek dark UI, rich user profiles, and interactive post engagement.

---

## 🚀 Features

| Feature | Details |
|---|---|
| **User Authentication** | Register, Login, Logout with secure bcrypt password hashing |
| **Post Management** | Create, Read, Update, Delete posts with category + cover image |
| **Tagging System** | Add tags to posts, browse posts by tag |
| **Likes (AJAX)** | Like/unlike posts without page reload |
| **Comments** | Add and delete comments on posts |
| **User Profiles** | Public profile pages with bio, avatar, stats (likes/views/posts) |
| **Search** | Full-text search across post titles and content |
| **Category Filtering** | Filter posts by category via pill buttons |
| **Trending Sidebar** | Shows top posts by view count |
| **Image Uploads** | Cover images and avatars, auto-resized with Pillow |
| **View Counter** | Each post visit increments view count |
| **Pagination** | Posts paginated 6 per page |
| **Flash Messages** | Auto-dismiss notification system |
| **Responsive Design** | Mobile-friendly layout |

---

## 🗂 Project Structure

```
inkwell/
├── app.py               # App factory + extensions init
├── models.py            # SQLAlchemy models (User, Post, Comment, Like, Tag)
├── forms.py             # WTForms form classes
├── requirements.txt
├── routes/
│   ├── auth.py          # /register, /login, /logout
│   ├── blog.py          # Post CRUD, like, comment, tag routes
│   └── user.py          # Profile view + edit
├── static/
│   ├── css/style.css    # Custom dark-ink themed CSS
│   ├── js/main.js       # AJAX likes, image preview, flash dismiss
│   └── uploads/         # User-uploaded avatars and cover images
└── templates/
    ├── base.html
    ├── auth/            # login.html, register.html
    ├── blog/            # index.html, post_detail.html, post_form.html, tag.html
    └── user/            # profile.html, edit_profile.html
```

---

## ⚙️ Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open browser at
http://127.0.0.1:5000
```

No additional configuration needed — SQLite database is created automatically on first run.

---

## 🛢 Database Models

- **User** → username, email, password (hashed), bio, avatar, joined_at
- **Post** → title, content, category, cover_image, views, timestamps, FK:User
- **Comment** → content, timestamp, FK:User, FK:Post
- **Like** → FK:User, FK:Post (unique constraint prevents double-liking)
- **Tag** → name (many-to-many with Post via post_tags)

---

## 📚 Tech Stack

- **Backend**: Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt, Flask-WTF
- **Database**: SQLite (via SQLAlchemy ORM)
- **Frontend**: Jinja2 templates, custom CSS (dark theme), vanilla JS
- **Image Processing**: Pillow (auto-resize on upload)
- **Fonts**: Google Fonts (Inter + Playfair Display), Font Awesome icons
