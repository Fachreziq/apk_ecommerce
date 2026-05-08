import os
from flask import Flask, render_template, redirect, request, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

# =========================
# FLASK CONFIG
# =========================

app = Flask(__name__)

app.config['SECRET_KEY'] = 'secretkey'

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

db_path = os.path.join(BASE_DIR, 'database.db')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = 'static/images'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)

# =========================
# DATABASE MODEL
# =========================

class Product(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    nama = db.Column(db.String(100))

    harga = db.Column(db.Integer)

    gambar = db.Column(db.String(200))


class Order(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    nama_produk = db.Column(db.String(100))

    status = db.Column(db.String(100))

# =========================
# CREATE DATABASE
# =========================

with app.app_context():

    db.create_all()

    if Product.query.count() == 0:

        products = [

            Product(
                nama='Fila Vintage 80s',
                harga=350000,
                gambar='fila80s.jpg'
            ),

            Product(
                nama='Sergio Tacchini Retro',
                harga=450000,
                gambar='sergio80s.jpg'
            ),

            Product(
                nama='Ellesse Classic 80s',
                harga=550000,
                gambar='ellesse80s.jpg'
            ),

            Product(
                nama='Adidas Track Jacket',
                harga=500000,
                gambar='adidas80s.jpg'
            ),

            Product(
                nama='Nike Retro Windbreaker',
                harga=600000,
                gambar='nike80s.jpg'
            )

        ]

        db.session.add_all(products)

        db.session.commit()

# =========================
# HOME
# =========================

@app.route('/')
def home():

    search = request.args.get('search')

    if search:

        products = Product.query.filter(
            Product.nama.contains(search)
        ).all()

    else:

        products = Product.query.all()

    return render_template(
        'index.html',
        products=products
    )

# =========================
# ADD TO CART
# =========================

@app.route('/buy/<int:id>')
def buy(id):

    product = Product.query.get_or_404(id)

    order = Order(
        nama_produk=product.nama,
        status='Di Keranjang'
    )

    db.session.add(order)

    db.session.commit()

    flash('Produk berhasil ditambahkan ke keranjang!')

    return redirect('/cart')

# =========================
# CART
# =========================

@app.route('/cart')
def cart():

    items = Order.query.filter_by(
        status='Di Keranjang'
    ).all()

    return render_template(
        'cart.html',
        items=items
    )

# =========================
# CHECKOUT
# =========================

@app.route('/checkout')
def checkout():

    items = Order.query.filter_by(
        status='Di Keranjang'
    ).all()

    return render_template(
        'checkout.html',
        items=items
    )

# =========================
# PROCESS CHECKOUT
# =========================

@app.route('/proses_checkout', methods=['POST'])
def proses_checkout():

    items_in_cart = Order.query.filter_by(
        status='Di Keranjang'
    ).all()

    if not items_in_cart:

        flash('Keranjang kosong!')

        return redirect('/cart')

    for item in items_in_cart:

        item.status = 'Sedang Diproses'

    db.session.commit()

    flash(
        'Checkout berhasil! Pesanan sedang diproses.'
    )

    return redirect('/orders')

# =========================
# ORDERS
# =========================

@app.route('/orders')
def orders():

    orders = Order.query.all()

    return render_template(
        'orders.html',
        orders=orders
    )

# =========================
# UPDATE STATUS
# =========================

@app.route('/update/<int:id>')
def update(id):

    if 'admin' not in session:

        return redirect('/admin/login')

    order = Order.query.get_or_404(id)

    if order.status == 'Sedang Diproses':

        order.status = 'Dikemas'

    elif order.status == 'Dikemas':

        order.status = 'Dikirim'

    elif order.status == 'Dikirim':

        order.status = 'Dalam Perjalanan'

    elif order.status == 'Dalam Perjalanan':

        order.status = 'Paket Diterima'

    db.session.commit()

    flash('Status order berhasil diupdate!')

    return redirect('/admin')

# =========================
# CANCEL ORDER
# =========================

@app.route('/cancel/<int:id>')
def cancel_order(id):

    order = Order.query.get_or_404(id)

    db.session.delete(order)

    db.session.commit()

    flash('Pesanan berhasil dihapus!')

    return redirect('/cart')

# =========================
# ADMIN LOGIN
# =========================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        if username == 'admin' and password == 'admin123':

            session['admin'] = True

            return redirect('/admin')

        else:

            flash('Username atau password salah!')

    return render_template('admin_login.html')

# =========================
# ADMIN LOGOUT
# =========================

@app.route('/admin/logout')
def admin_logout():

    session.pop('admin', None)

    return redirect('/')

# =========================
# ADMIN DASHBOARD
# =========================

@app.route('/admin')
def admin():

    if 'admin' not in session:

        return redirect('/admin/login')

    products = Product.query.all()

    orders = Order.query.all()

    total_produk = Product.query.count()

    total_orders = Order.query.count()

    return render_template(
        'admin.html',
        products=products,
        orders=orders,
        total_produk=total_produk,
        total_orders=total_orders
    )

# =========================
# UPLOAD PRODUCT
# =========================

@app.route('/admin/upload', methods=['GET', 'POST'])
def upload_product():

    if 'admin' not in session:

        return redirect('/admin/login')

    if request.method == 'POST':

        nama = request.form['nama']

        harga = request.form['harga']

        file = request.files['gambar']

        filename = secure_filename(file.filename)

        file.save(
            os.path.join(
                app.config['UPLOAD_FOLDER'],
                filename
            )
        )

        product = Product(
            nama=nama,
            harga=harga,
            gambar=filename
        )

        db.session.add(product)

        db.session.commit()

        flash('Produk berhasil ditambahkan!')

        return redirect('/admin')

    return render_template('upload_product.html')

# =========================
# DELETE PRODUCT
# =========================

@app.route('/admin/delete/<int:id>')
def delete_product(id):

    if 'admin' not in session:

        return redirect('/admin/login')

    product = Product.query.get_or_404(id)

    db.session.delete(product)

    db.session.commit()

    flash('Produk berhasil dihapus!')

    return redirect('/admin')

# =========================
# EDIT PRODUCT
# =========================

@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):

    if 'admin' not in session:

        return redirect('/admin/login')

    product = Product.query.get_or_404(id)

    if request.method == 'POST':

        product.nama = request.form['nama']

        product.harga = request.form['harga']

        file = request.files['gambar']

        if file.filename != '':

            filename = secure_filename(file.filename)

            file.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    filename
                )
            )

            product.gambar = filename

        db.session.commit()

        flash('Produk berhasil diupdate!')

        return redirect('/admin')

    return render_template(
        'edit_product.html',
        product=product
    )

# =========================
# REGISTER
# =========================

@app.route('/register')
def register():

    return render_template('register.html')

# =========================
# RUN APP
# =========================

if __name__ == '__main__':

    app.run(debug=True)