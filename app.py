
import os
from flask import Flask
from database import init_db
import routes

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'bibliotheque-local-development')


routes.init_routes(app)

if __name__ == '__main__':
   
    if not init_db():
        raise SystemExit("Démarrage interrompu : MySQL/XAMPP est indisponible.")
    app.run(debug=True, host='0.0.0.0', port=5000)
