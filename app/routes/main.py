"""
Main Routes (app/routes/main.py)
--------------------------------
Handles the landing page and any static informational pages.
"""

from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Landing page."""
    return render_template('main/index.html')


@main_bp.route('/about')
def about():
    """About page."""
    return render_template('main/about.html')
