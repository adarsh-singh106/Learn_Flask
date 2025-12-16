from flask import Blueprint

# 1. Create the Blueprint object
# The first argument, 'auth', is the name of the blueprint.
# The second argument, __name__, tells the blueprint where it's defined.
# The third argument tells Flask where to find the templates for this blueprint.
auth = Blueprint('auth', __name__, template_folder='templates')

# 2. Import the routes
# This import is at the bottom to avoid circular dependencies.
# The routes file needs to import the 'auth' blueprint object from this file,
# so we import the routes *after* the blueprint has been created.
from app.auth import routes