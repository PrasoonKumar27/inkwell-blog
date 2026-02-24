from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from extensions import db, bcrypt
from models import User, Post
from forms import UpdateProfileForm
import os, uuid
from PIL import Image

user = Blueprint('user', __name__)


def save_avatar(file, size=(150, 150)):
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"avatar_{uuid.uuid4().hex}.{ext}"
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    img = Image.open(file)
    img.thumbnail(size)
    img.save(path)
    return filename


@user.route('/profile/<string:username>')
def profile(username):
    u = User.query.filter_by(username=username).first_or_404()
    posts = Post.query.filter_by(author=u).order_by(Post.created_at.desc()).all()
    total_likes = sum(p.like_count() for p in posts)
    total_views = sum(p.views for p in posts)
    return render_template('user/profile.html', u=u, posts=posts,
                           total_likes=total_likes, total_views=total_views, title=u.username)


@user.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    form = UpdateProfileForm()
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.email = form.email.data
        current_user.bio = form.bio.data
        if form.avatar.data:
            current_user.avatar = save_avatar(form.avatar.data)
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('user.profile', username=current_user.username))
    elif __import__('flask').request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.bio.data = current_user.bio
    return render_template('user/edit_profile.html', form=form, title='Edit Profile')
