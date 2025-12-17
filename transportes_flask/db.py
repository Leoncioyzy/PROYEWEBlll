import pymysql

def get_connection():
    """
    Crea y retorna una conexión a la base de datos MySQL
    Devuelve tuplas para usar con índices en las plantillas
    """
    try:
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='sistema_transportes',
            port=3306,
            autocommit=False,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.Cursor
        )
        return conn
    except pymysql.Error as e:
        print(f"Error conectando a la base de datos: {e}")
        raise