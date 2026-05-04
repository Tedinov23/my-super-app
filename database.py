import sqlite3

def create_connection():
    # Menghubungkan ke file database (akan dibuat otomatis jika belum ada)
    conn = sqlite3.connect('my_data.db', check_same_thread=False)
    return conn

def create_tables():
    conn = create_connection()
    cursor = conn.cursor()
    
    # 1. Tabel Inventaris
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_barang TEXT,
            kategori TEXT,
            status TEXT,
            tgl_update DATE
        )
    ''')
    
    # 2. Tabel Finance
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS finance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            simbol TEXT,
            jumlah REAL,
            harga_beli REAL,
            kategori TEXT
        )
    ''')

    # 3. Tabel Cyber Security (Password Vault)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT,
            username TEXT,
            password_encrypted TEXT
        )
    ''')

    # 4. Tabel Fitness (Modul Baru)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fitness (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            latihan TEXT,
            beban REAL,
            reps INTEGER,
            set_ke INTEGER,
            tanggal DATE
        )
    ''')

    conn.commit()
    conn.close()

# --- FUNGSI CRUD INVENTORY ---
def add_data(nama, kategori, status, tgl):
    conn = create_connection()
    with conn:
        conn.execute('INSERT INTO inventory(nama_barang, kategori, status, tgl_update) VALUES (?,?,?,?)', 
                   (nama, kategori, status, tgl))
    conn.close()

def view_all_data():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM inventory')
    data = cursor.fetchall()
    conn.close()
    return data

def delete_data(item_id):
    conn = create_connection()
    with conn:
        conn.execute('DELETE FROM inventory WHERE id=?', (item_id,))
    conn.close()

# --- FUNGSI CRUD FINANCE ---
def add_asset(simbol, jumlah, harga_beli, kategori):
    conn = create_connection()
    with conn:
        conn.execute('INSERT INTO finance(simbol, jumlah, harga_beli, kategori) VALUES (?,?,?,?)', 
                   (simbol, jumlah, harga_beli, kategori))
    conn.close()

def view_assets():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM finance')
    data = cursor.fetchall()
    conn.close()
    return data

# --- FUNGSI CRUD CYBER SECURITY (PASSWORD VAULT) ---
def save_credential(platform, user, pwd_encrypted):
    conn = create_connection()
    with conn:
        conn.execute('INSERT INTO credentials(platform, username, password_encrypted) VALUES (?,?,?)', 
                   (platform, user, pwd_encrypted))
    conn.close()

def view_credentials():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM credentials')
    data = cursor.fetchall()
    conn.close()
    return data

# --- FUNGSI CRUD FITNESS (Modul Baru) ---
def add_fitness_log(latihan, beban, reps, set_ke, tanggal):
    conn = create_connection()
    with conn:
        conn.execute('INSERT INTO fitness(latihan, beban, reps, set_ke, tanggal) VALUES (?,?,?,?,?)', 
                   (latihan, beban, reps, set_ke, tanggal))
    conn.close()

def view_fitness_logs():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM fitness ORDER BY tanggal DESC')
    data = cursor.fetchall()
    conn.close()
    return data