from flask import Blueprint

# 1. Create the Blueprint object
main = Blueprint('main', __name__, template_folder='templates')

# 2. Import the routes at the bottom
from app.main import routes