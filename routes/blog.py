from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, current_app, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Post, Comment, Like, Tag
from forms import PostForm, CommentForm
import os, uuid
from PIL import Image

blog = Blueprint('blog', __name__)


def save_image(file, folder='uploads', size=(800, 400)):
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    img = Image.open(file)
    img.thumbnail(size)
    img.save(path)
    return filename


def process_tags(tag_string):
    tags = []
    if tag_string:
        for name in [t.strip().lower() for t in tag_string.split(',') if t.strip()]:
            tag = Tag.query.filter_by(name=name).first()
            if not tag:
                tag = Tag(name=name)
                db.session.add(tag)
            tags.append(tag)
    return tags


@blog.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    search = request.args.get('search', '').strip()
    query = Post.query
    if category:
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Post.title.ilike(f'%{search}%') | Post.content.ilike(f'%{search}%'))
    posts = query.order_by(Post.created_at.desc()).paginate(page=page, per_page=6)
    trending = Post.query.order_by(Post.views.desc()).limit(5).all()
    all_tags = Tag.query.all()
    return render_template('blog/index.html', posts=posts, trending=trending,
                           all_tags=all_tags, category=category, search=search, title='Inkwell Blog')


@blog.route('/post/new', methods=['GET', 'POST'])
@login_required
def new_post():
    form = PostForm()
    if form.validate_on_submit():
        cover = ''
        if form.cover_image.data:
            cover = save_image(form.cover_image.data)
        post = Post(
            title=form.title.data,
            content=form.content.data,
            category=form.category.data,
            cover_image=cover,
            author=current_user
        )
        post.tags = process_tags(form.tags.data)
        db.session.add(post)
        db.session.commit()
        flash('Post published!', 'success')
        return redirect(url_for('blog.view_post', post_id=post.id))
    return render_template('blog/post_form.html', form=form, title='New Post', legend='New Post')


@blog.route('/post/<int:post_id>')
def view_post(post_id):
    post = Post.query.get_or_404(post_id)
    post.views += 1
    db.session.commit()
    form = CommentForm()
    user_liked = False
    if current_user.is_authenticated:
        user_liked = Like.query.filter_by(user_id=current_user.id, post_id=post.id).first() is not None
    return render_template('blog/post_detail.html', post=post, form=form, user_liked=user_liked, title=post.title)


@blog.route('/post/<int:post_id>/comment', methods=['POST'])
@login_required
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    if form.validate_on_submit():
        comment = Comment(content=form.content.data, commenter=current_user, post=post)
        db.session.add(comment)
        db.session.commit()
        flash('Comment added!', 'success')
    return redirect(url_for('blog.view_post', post_id=post.id))


@blog.route('/post/<int:post_id>/like', methods=['POST'])
@login_required
def like_post(post_id):
    post = Post.query.get_or_404(post_id)
    existing = Like.query.filter_by(user_id=current_user.id, post_id=post.id).first()
    if existing:
        db.session.delete(existing)
        liked = False
    else:
        like = Like(user_id=current_user.id, post_id=post.id)
        db.session.add(like)
        liked = True
    db.session.commit()
    return jsonify({'liked': liked, 'count': post.like_count()})


@blog.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author != current_user:
        abort(403)
    form = PostForm()
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.category = form.category.data
        post.tags = process_tags(form.tags.data)
        if form.cover_image.data:
            post.cover_image = save_image(form.cover_image.data)
        db.session.commit()
        flash('Post updated!', 'success')
        return redirect(url_for('blog.view_post', post_id=post.id))
    elif request.method == 'GET':
        form.title.data = post.title
        form.content.data = post.content
        form.category.data = post.category
        form.tags.data = ', '.join([t.name for t in post.tags])
    return render_template('blog/post_form.html', form=form, title='Edit Post', legend='Edit Post')


@blog.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author != current_user:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'info')
    return redirect(url_for('blog.index'))


@blog.route('/tag/<string:tag_name>')
def posts_by_tag(tag_name):
    tag = Tag.query.filter_by(name=tag_name).first_or_404()
    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter(Post.tags.contains(tag)).order_by(Post.created_at.desc()).paginate(page=page, per_page=6)
    return render_template('blog/tag.html', tag=tag, posts=posts, title=f'#{tag.name}')


@blog.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    post_id = comment.post_id
    if comment.commenter != current_user and comment.post.author != current_user:
        abort(403)
    db.session.delete(comment)
    db.session.commit()
    flash('Comment removed.', 'info')
    return redirect(url_for('blog.view_post', post_id=post_id))
