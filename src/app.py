import os
from flask import Flask

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY')

import routes 

if __name__ == '__main__':
    app.run()
